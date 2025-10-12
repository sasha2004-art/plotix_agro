import os
import subprocess

# --- НАСТРОЙКИ ДЛЯ ПРОЕКТА "AGRO-ANALYST AI" ---

# Имя выходного файла
OUTPUT_FILENAME = "agro_analyst_ai_context.txt"

# Корневая директория проекта ('.' означает текущую директорию)
PROJECT_ROOT = "."

# Папки, которые нужно полностью исключить из сканирования.
# Адаптировано под Vue.js, FastAPI, Celery и Docker.
EXCLUDE_DIRS = {
    # Стандартные исключения
    "__pycache__",
    ".git",
    ".idea",
    # Виртуальные окружения Python
    ".venv",
    "venv",
    # Зависимости Frontend
    "node_modules",
    # Папки сборки
    "dist",
    "build",
    # Папки с данными и логами, которые не являются исходным кодом
    "data",  # Для временных .npy файлов, снимков и т.д.
    "logs",
    # Миграции базы данных (часто генерируются автоматически)
    "migrations",
    # Загружаемые пользователем файлы
    "uploads",
}

# Отдельные файлы, которые нужно исключить по имени.
EXCLUDE_FILES = {
    os.path.basename(__file__),  # Исключаем сам этот скрипт
    OUTPUT_FILENAME,             # Исключаем выходной файл
    # Файлы блокировки зависимостей (они большие и генерируемые)
    "package-lock.json",
    "yarn.lock",
    "poetry.lock",
    # Бинарные и временные файлы
    "celerybeat-schedule", # Файл расписания Celery
    "db.sqlite3",          # Если используется локальная SQLite для тестов
}

# Расширения файлов, которые ЯВЛЯЮТСЯ исходным кодом или важной частью проекта.
# Только файлы с этими расширениями будут включены.
INCLUDE_EXTENSIONS = {
    # Backend (Python)
    ".py",
    # Frontend (Vue.js)
    ".vue",
    ".js",
    ".html",
    ".css",
    # Файлы конфигурации и данных
    ".json", # Включая package.json, tsconfig.json и т.д.
    ".yml",
    ".yaml",
    ".ini",    # Для конфигов типа alembic.ini
    # Документация и текстовые файлы
    ".md",
    ".txt",
}

# Имена файлов, которые нужно включить ВСЕГДА, даже если их расширение
# не указано в INCLUDE_EXTENSIONS.
INCLUDE_FILENAMES = {
    "Dockerfile",
    "docker-compose.yml", # Явно включаем, т.к. это ключевой файл архитектуры
    "requirements.txt",
    ".gitignore",
    ".env.example", # Включаем пример переменных окружения
    # ВНИМАНИЕ: Включение .env может привести к утечке секретов!
    # Оставьте закомментированным, если не уверены.
    # ".env",
    "nginx.conf",
}

# --- КОНЕЦ НАСТРОЕК ---


def get_project_structure():
    """
    Генерирует строковое представление структуры проекта с помощью утилиты tree.
    """
    print("Генерация структуры проекта...")
    try:
        # Формируем команду для tree, исключая указанные директории
        # -I - это флаг для исключения паттернов (папок/файлов)
        exclude_pattern = "|".join(EXCLUDE_DIRS)

        # Запускаем команду tree.
        command = ["tree", PROJECT_ROOT, "-I", exclude_pattern]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            encoding="utf-8",
        )
        return result.stdout
    except (FileNotFoundError, subprocess.CalledProcessError) as e:
        print(
            f" (!) Не удалось выполнить команду 'tree'. Убедитесь, что она установлена и доступна в PATH."
        )
        print(f" (!) Ошибка: {e}")
        return "Структура проекта не может быть сгенерирована, так как утилита 'tree' не найдена или вернула ошибку.\n"


def collect_project_files_content():
    """
    Собирает содержимое всех указанных файлов в проекте
    на основе настроек INCLUDE_EXTENSIONS и INCLUDE_FILENAMES.
    """
    print("Сбор содержимого файлов проекта...")
    all_content = []

    for root, dirs, files in os.walk(PROJECT_ROOT, topdown=True):
        # Исключаем нежелательные директории из дальнейшего обхода
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]

        for file in sorted(files): # Сортируем для последовательного вывода
            file_path = os.path.join(root, file)
            # Нормализуем путь для консистентности на разных ОС
            relative_path = os.path.relpath(file_path, PROJECT_ROOT).replace("\\", "/")

            # Проверяем, нужно ли включать этот файл
            _, extension = os.path.splitext(file)
            should_include = (
                file in INCLUDE_FILENAMES or extension in INCLUDE_EXTENSIONS
            )

            # Пропускаем файл, если он не подходит или находится в списке исключений по имени
            if not should_include or file in EXCLUDE_FILES:
                continue

            print(f"  -> Добавляется файл: {relative_path}")

            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()

                # Формируем блок для этого файла
                file_block = (
                    f"--- НАЧАЛО ФАЙЛА: {relative_path} ---\n\n"
                    f"{content}\n\n"
                    f"--- КОНЕЦ ФАЙЛА: {relative_path} ---\n"
                )
                all_content.append(file_block)
            except Exception as e:
                print(f" (!) Не удалось прочитать файл {relative_path}: {e}")
                all_content.append(
                    f"--- НЕ УДАЛОСЬ ПРОЧИТАТЬ ФАЙЛ: {relative_path} | Ошибка: {e} ---\n"
                )

    return "\n\n".join(all_content)


def main():
    """
    Главная функция для выполнения всех шагов.
    """
    # Шаг 1: Получаем структуру проекта
    project_structure = get_project_structure()

    # Шаг 2: Получаем содержимое всех нужных файлов
    files_content = collect_project_files_content()

    # Шаг 3: Записываем всё в один файл
    print(f"Запись результатов в файл '{OUTPUT_FILENAME}'...")
    try:
        with open(OUTPUT_FILENAME, "w", encoding="utf-8") as f:
            f.write("=" * 20 + " СТРУКТУРА ПРОЕКТА " + "=" * 20 + "\n\n")
            f.write(project_structure)
            f.write("\n\n" + "=" * 20 + " СОДЕРЖИМОЕ ФАЙЛОВ " + "=" * 20 + "\n\n")
            f.write(files_content)
        print(f"\nГотово! Вся информация о проекте сохранена в файле '{OUTPUT_FILENAME}'.")
    except IOError as e:
        print(f" (!) Произошла ошибка при записи в файл: {e}")


if __name__ == "__main__":
    main()