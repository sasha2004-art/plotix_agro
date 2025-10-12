# **Технический бриф для AI-агентов: Проект "Plotix-Agro"**

**Версия:** 1.1
**Дата:** 12.10.2025

**Цель документа:** Предоставить полный технический контекст для AI-агентов по разработке кода. Этот документ является **единственным источником правды (Single Source of Truth)** по архитектуре, API, моделям данных и ключевым алгоритмам.

---

## **1. Обзор Проекта**

**Задача:** Создание SaaS-платформы "Plotix-Agro" для AI-анализа здоровья сельскохозяйственных полей по спутниковым снимкам.

**Ключевой пользовательский сценарий:**
1.  Пользователь регистрируется и входит в систему.
2.  На интерактивной карте он очерчивает границы своего поля.
3.  Он запускает анализ поля.
4.  Система проводит двухэтапный анализ:
    *   **Быстрый (10-15 секунд):** Мгновенно показывает NDVI-слой на карте.
    *   **Детальный (5-10 минут):** Уточняет границы поля с помощью ИИ, рассчитывает несколько вегетационных индексов (NDVI, EVI, VARI) и строит графики.
5.  Пользователь просматривает результаты в виде интерактивных слоев на карте и графиков в модальном окне.

**Технологический стек:**
*   **Фронтенд:** Vue.js 3 (с использованием Vite), Mapbox GL JS, Axios, Chart.js
*   **Бэкенд:** FastAPI (Python 3.10+), SQLAlchemy, PostGIS, Celery
*   **База данных:** PostgreSQL с расширением PostGIS
*   **Очередь задач:** Redis (для Celery)
*   **ML Воркер:** Python, PyTorch, Transformers, Rasterio, GeoPandas

---

## **2. Архитектура Системы**

Система состоит из 4-х основных сервисов:
1.  **Frontend (Vue.js):** Клиентское приложение, с которым взаимодействует пользователь.
2.  **Backend (FastAPI):** Управляет пользователями, полями, задачами анализа и связью с клиентом через REST API и WebSockets.
3.  **Database (PostgreSQL + PostGIS):** Хранит всю информацию о пользователях, их полях и результатах анализа.
4.  **ML-Worker (Celery + Python):** Выполняет тяжелые вычисления: загрузку снимков, запуск ML-моделей и расчет индексов.

**Поток данных при запуске анализа:**
`Frontend -> Backend (API) -> Очередь (Redis) -> ML-Worker -> Backend (Callback) -> Frontend (WebSocket)`

---

## **3. Схема Базы Данных (PostgreSQL + PostGIS)**

### Таблица `users`
Хранит информацию о пользователях.
| Колонка | Тип | Ограничения | Описание |
| :--- | :--- | :--- | :--- |
| `id` | `Integer` | `PRIMARY KEY` | Уникальный идентификатор |
| `email` | `String(255)` | `UNIQUE`, `NOT NULL` | Email пользователя |
| `full_name` | `String(100)` | `NOT NULL` | Полное имя |
| `hashed_password` | `String` | `NOT NULL` | Хэш пароля |
| `created_at` | `DateTime` | `DEFAULT now()` | Дата регистрации |

### Таблица `fields`
Хранит информацию о полях, созданных пользователями.
| Колонка | Тип | Ограничения | Описание |
| :--- | :--- | :--- | :--- |
| `id` | `Integer` | `PRIMARY KEY` | Уникальный идентификатор |
| `owner_id` | `Integer` | `FOREIGN KEY(users.id)` | ID владельца поля |
| `name` | `String(100)` | `NOT NULL` | Название поля |
| `geometry` | `GEOMETRY(Polygon)` | `NOT NULL` | Геометрия поля в формате PostGIS |
| `area_hectares` | `Float` | `NOT NULL` | Площадь поля в гектарах |
| `created_at` | `DateTime` | `DEFAULT now()` | Дата создания |

### Таблица `analysis_results`
Хранит результаты и статусы анализов.
| Колонка | Тип | Ограничения | Описание |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY` | Уникальный ID анализа |
| `field_id` | `Integer` | `FOREIGN KEY(fields.id)` | ID анализируемого поля |
| `task_id` | `String` | `UNIQUE` | ID задачи в Celery |
| `status` | `String` | `NOT NULL` | `PENDING`, `PROCESSING`, `SUCCESS`, `FAILED` |
| `analysis_type` | `String` | `NOT NULL` | `FAST` или `DETAILED` |
| `result_data` | `JSONB` | | Результаты в формате JSON |
| `created_at` | `DateTime` | `DEFAULT now()` | Время запуска |
| `completed_at` | `DateTime` | `NULLABLE` | Время завершения |

**Пример `result_data` для детального анализа:**
```json
{
  "corrected_geometry": { "... GeoJSON ..."},
  "layers": {
    "ndvi": "/media/results/task_id/ndvi.tiff",
    "evi": "/media/results/task_id/evi.tiff",
    "vari": "/media/results/task_id/vari.tiff"
  },
  "charts": {
    "ndvi_histogram": [ {"range": "0.1-0.2", "pixels": 500}, {"range": "0.2-0.3", "pixels": 1500} ]
  }
}
```

---

## **4. Контракт API Бэкенда (FastAPI)**

**Базовый URL:** `/api/v1`

### Аутентификация
*   `POST /auth/register`
    *   **Описание:** Регистрация нового пользователя.
    *   **Тело запроса:** `{ "full_name": "...", "email": "...", "password": "..." }`
    *   **Ответ:** `201 Created` с данными пользователя.
*   `POST /auth/login`
    *   **Описание:** Вход пользователя.
    *   **Тело запроса:** `(form_data) username=email&password=...`
    *   **Ответ:** `200 OK` с `access_token`.

### Поля
*   `POST /fields`
    *   **Описание:** Создание нового поля.
    *   **Auth:** Требуется JWT токен.
    *   **Тело запроса:** `{ "name": "Мое поле", "geometry": { ... GeoJSON ... } }`
    *   **Ответ:** `201 Created` с данными нового поля.
*   `GET /fields`
    *   **Описание:** Получение списка всех полей текущего пользователя.
    *   **Auth:** Требуется JWT токен.
    *   **Ответ:** `200 OK` с массивом объектов полей.

### Анализ
*   `POST /analysis/fast/{field_id}`
    *   **Описание:** Запускает быстрый NDVI-анализ.
    *   **Auth:** Требуется JWT токен.
    *   **Ответ:** `202 Accepted` с `{ "message": "Fast analysis started", "task_id": "..." }`.
*   `POST /analysis/detailed/{field_id}`
    *   **Описание:** Запускает полный детальный анализ.
    *   **Auth:** Требуется JWT токен.
    *   **Ответ:** `202 Accepted` с `{ "message": "Detailed analysis started", "task_id": "..." }`.

### WebSocket
*   **URL:** `/ws`
*   **Описание:** Устанавливает WebSocket соединение после аутентификации для получения обновлений в реальном времени. Клиент должен передать свой JWT токен при подключении.
*   **Сообщения от сервера к клиенту:**
    *   **Обновление статуса:**
        ```json
        { "event": "status_update", "task_id": "...", "status": "Correcting geometry..." }
        ```
    *   **Завершение быстрого анализа:**
        ```json
        { "event": "fast_analysis_complete", "result": { "layer_url": "/media/.../ndvi.tiff" } }
        ```
    *   **Завершение детального анализа:**
        ```json
        { "event": "detailed_analysis_complete", "result": { ... полные данные из result_data ... } }
        ```

---

## **5. Архитектура Фронтенда (Vue.js)**

### Ключевые Компоненты
*   **Views (Страницы):**
    *   `LandingView.vue`: Публичный лендинг.
    *   `LoginView.vue`, `RegisterView.vue`: Формы аутентификации.
    *   `DashboardView.vue`: Основной интерфейс после входа.
    *   `SettingsView.vue`: Страница настроек.
    *   `NotFoundView.vue`: Страница 404.
*   **Shared Components (Переиспользуемые):**
    *   `Sidebar.vue`: Навигационная панель в дашборде.
    *   `MapComponent.vue`:
        *   **Props:** `fields: Array` (для отображения), `activeLayers: Array` (слои анализа).
        *   **Emits:** `@polygon-drawn(geometry)` (когда пользователь закончил рисовать).
    *   `FieldList.vue`: Отображает сетку из `FieldCard.vue`.
    *   `FieldDetailModal.vue`:
        *   **Props:** `field: Object`.
        *   **Содержит:** `ChartComponent.vue`, вкладки для статистики и истории.

---

## **6. Ключевые Алгоритмы (ML Worker)**

### Задача: Быстрый анализ (`tasks.run_fast_analysis`)
1.  **Вход:** `field_id`, `user_geometry`.
2.  **Поиск снимка:** Через STAC API (Element 84) найти самый свежий снимок Sentinel-2 за последние 30 дней с покрытием облачности < 20%.
3.  **Загрузка данных:** Загрузить только необходимые каналы (B4 - Red, B8 - NIR) в низком разрешении.
4.  **Расчет:** Вырезать данные по `user_geometry` и рассчитать NDVI: `(B8 - B4) / (B8 + B4)`.
5.  **Сохранение:** Сохранить результат как GeoTIFF.
6.  **Callback:** Вызвать эндпоинт на бэкенде, передав путь к файлу и `task_id`.

### Задача: Детальный анализ (`tasks.run_detailed_analysis`)
1.  **Вход:** `field_id`, `user_geometry`.
2.  **Поиск снимка:** **Через STAC API найти самый свежий снимок Sentinel-2 за последние 45 дней с минимально возможным покрытием облачности (в идеале < 5%). Стратегия поиска: отсортировать снимки за период сначала по облачности (по возрастанию), а затем по дате (по убыванию) и взять первый.**
3.  **Загрузка данных:** Загрузить каналы B2, B3, B4, B8 (Blue, Green, Red, NIR) в высоком разрешении (10м).
4.  **Шаг А: Коррекция геометрии:**
    *   Подать фрагмент снимка в модель `IBM/NASA/Prithvi-100M`.
    *   Получить маску семантической сегментации для типа "поле/пашня".
    *   Преобразовать растровую маску в точный векторный полигон (`corrected_geometry`).
5.  **Шаг Б: Расчет индексов:**
    *   Используя **`corrected_geometry`**, вырезать данные из каналов.
    *   Рассчитать NDVI, EVI (`2.5 * (B8 - B4) / (B8 + 6*B4 - 7.5*B2 + 1)`), VARI (`(B3 - B4) / (B3 + B4 - B2)`).
6.  **Шаг В: Агрегация данных:**
    *   Для каждого индекса построить гистограмму распределения значений.
7.  **Сохранение:** Сохранить каждый слой как отдельный GeoTIFF.
8.  **Callback:** Сформировать итоговый JSON (см. схему БД) и отправить его на бэкенд.

---

## **7. Переменные Окружения (`.env`)**

### Frontend (`.env`)
```
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_WS_URL=ws://localhost:8000/ws
VITE_MAPBOX_API_KEY=pk.your_mapbox_api_key```

### Backend (`.env`)
```
DATABASE_URL=postgresql://plotix_user:plotix_pass@localhost:5432/plotix_db
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
SECRET_KEY=your_jwt_secret
CORS_ORIGIN=http://localhost:5173
```

### ML Worker (`.env`)
```
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
BACKEND_CALLBACK_URL=http://localhost:8000/api/v1/analysis/callback
HUGGING_FACE_HUB_URL=https://hf-mirror.com
```

### PostgreSQL (для `docker-compose.yml`)
```
POSTGRES_USER=plotix_user
POSTGRES_PASSWORD=plotix_pass
POSTGRES_DB=plotix_db
```