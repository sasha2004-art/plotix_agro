# Деплой Plotix Agro на VPS

Проект собирается и запускается через **Docker Compose**. Всё поднимается одной командой,
наружу торчит только Nginx на 80 порту (он же проксирует API и WebSocket на бэкенд).

```
Интернет → :80 (frontend/nginx) ─┬─ /            → Vue-статика
                                 ├─ /api/*        → backend:8000
                                 └─ /ws           → backend:8000 (WebSocket)
backend ──→ db (Postgres), redis (брокер)
ml_worker ──→ redis, коллбэк в backend
```

---

## 0. Что нужно заранее

- VPS с Ubuntu 22.04/24.04 (минимум 2 GB RAM, лучше 4 GB — ml_worker с GDAL тяжёлый).
- Домен (необязательно, но желательно для HTTPS).
- Токен Mapbox: https://account.mapbox.com/access-tokens/
- Ключ Groq API: https://console.groq.com/keys

---

## 1. Подготовка VPS

Подключись по SSH и обнови систему:

```bash
ssh root@<IP_VPS>
apt update && apt upgrade -y
```

### Установка Docker и Docker Compose

```bash
curl -fsSL https://get.docker.com | sh
apt install -y docker-compose-plugin git
systemctl enable --now docker
docker --version && docker compose version
```

### (Рекомендуется) создать отдельного пользователя

```bash
adduser deploy
usermod -aG docker deploy
su - deploy
```

### Файрвол

```bash
apt install -y ufw
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable
```

Порты 5432 (Postgres) и 6379 (Redis) **наружу не открываем** — они доступны только
внутри docker-сети, это уже настроено в `docker-compose.yml`.

---

## 2. Забираем код на VPS

```bash
git clone <URL_РЕПОЗИТОРИЯ> plotix
cd plotix
```

Если репозиторий приватный — настрой SSH-ключ или используй токен доступа.

---

## 3. Настраиваем переменные окружения

```bash
cp .env.example .env
nano .env
```

Заполни обязательные поля:

| Переменная | Что писать |
|---|---|
| `POSTGRES_PASSWORD` | сложный пароль |
| `SECRET_KEY` | вывод `openssl rand -hex 32` |
| `WORKER_SECRET_TOKEN` | случайная строка (одинаковая для backend и ml_worker — уже так настроено) |
| `CORS_ORIGIN` | `https://твой-домен.ru` (или `http://<IP_VPS>`) |
| `VITE_MAPBOX_ACCESS_TOKEN` | `pk.xxx` из Mapbox |
| `GROQ_API_KEY` | ключ Groq |
| `HUGGING_FACE_HUB_URL` | `https://huggingface.co` (или зеркало `https://hf-mirror.com`) |

Проверь `.env` — в нём не должно быть пробелов вокруг `=` и кавычек быть не должно.

---

## 4. Сборка и запуск

```bash
docker compose build        # сборка образов (первый раз ~5-15 мин)
docker compose up -d        # запуск в фоне
```

Проверить статус:

```bash
docker compose ps
```

Все сервисы должны быть `Up` (backend, db, redis, ml_worker, frontend).

---

## 5. Проверка работоспособности

```bash
# логи бэкенда
docker compose logs -f backend

# логи воркера (там видно, как приходят задачи)
docker compose logs -f ml_worker

# проверка, что API отвечает
curl -i http://localhost/api/v1/fields/
```

Открой в браузере `http://<IP_VPS>` — должен загрузиться фронтенд.

---

## 6. HTTPS и домен (по желанию, но настоятельно рекомендуется)

### Вариант А — через Nginx на хосте + Certbot

Останавливаем фронт-контейнер, который слушает 80 порт:

```bash
docker compose stop frontend
```

Ставим nginx и certbot на хост:

```bash
apt install -y nginx certbot python3-certbot-nginx
```

Конфиг `/etc/nginx/sites-available/plotix`:

```nginx
server {
    listen 80;
    server_name твой-домен.ru;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

> В этом случае поменяй в `docker-compose.yml` у `frontend` проброс порта
> `"80:80"` на `"8080:80"`, чтобы не было конфликта с nginx на хосте.

Активируем сайт и выпускаем сертификат:

```bash
ln -s /etc/nginx/sites-available/plotix /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
certbot --nginx -d твой-домен.ru
```

Certbot сам пропишет HTTPS и редирект с HTTP.

### Вариант Б — быстрее: Caddy вместо Nginx (авто-HTTPS)

```bash
apt install -y caddy
```

`/etc/caddy/Caddyfile`:

```caddy
твой-домен.ru {
    reverse_proxy 127.0.0.1:8080
}
```

Тоже потребуется поменять проброс порта фронта на `8080:80`.

---

## 7. Обновление после пуша новых коммитов

```bash
cd ~/plotix
git pull
docker compose build
docker compose up -d
docker compose logs -f backend
```

---

## Полезные команды

```bash
docker compose restart backend     # перезапустить один сервис
docker compose down                # остановить всё (данные БД сохранятся в volume)
docker compose down -v             # остановить и УДАЛИТЬ базу (осторожно!)
docker compose logs -f             # все логи
docker exec -it plotix_db psql -U plotix_user -d plotix_db   # зайти в БД
```

---

## Частые проблемы

| Симптом | Решение |
|---|---|
| `backend` падает с `DATABASE_URL not set` | проверь `.env`, нет ли пробелов/кавычек |
| Фронт грузится, но API даёт 404 | проверь `VITE_API_BASE_URL` (должен быть пустой) и логи nginx |
| WebSocket не коннектится | проверь, что в `/etc/nginx` проброшен `Upgrade`/`Connection` |
| `ml_worker` падает по памяти | увеличь RAM VPS или swap, либо снизь `--concurrency` в `ml_worker/Dockerfile` |
| Порт 80 занят | останови системный nginx/apache: `systemctl stop nginx` |
