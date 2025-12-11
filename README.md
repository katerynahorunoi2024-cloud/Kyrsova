# Соціальна медіа-платформа

Повнофункціональний клієнт-серверний застосунок соціальної мережі з бек-ендом на C++ та двома клієнтами на Python.

## 📋 Загальний опис

Проект складається з трьох основних компонентів:

1. **Бек-енд (C++)** - REST API сервер з використанням Crow framework
2. **Десктопний клієнт (Python + PyQt6)** - повноцінний GUI застосунок
3. **Веб-клієнт (Python + Flask)** - сучасний веб-інтерфейс з адаптивним дизайном

## 🏗️ Архітектура

```
┌─────────────────┐
│  Desktop Client │ (PyQt6)
│     (Python)    │
└────────┬────────┘
         │
         │  HTTP/REST
         │
┌────────▼────────┐      ┌──────────────┐
│   Web Client    │◄─────┤   Browser    │
│  Flask (Python) │      └──────────────┘
└────────┬────────┘
         │
         │  HTTP/REST
         │
┌────────▼────────┐      ┌──────────────┐
│   C++ Server    │◄────►│   SQLite DB  │
│   (Crow)        │      └──────────────┘
└─────────────────┘
         │
         ▼
    [uploads/]
```

## 📂 Структура проекту

```
social_media_platform/
├── server_cpp/              # Бек-енд на C++
│   ├── src/
│   │   ├── main.cpp
│   │   ├── database.h/cpp
│   │   ├── user_handler.h/cpp
│   │   ├── post_handler.h/cpp
│   │   └── utils.h/cpp
│   ├── uploads/
│   ├── CMakeLists.txt
│   └── README.md
│
├── desktop_client_py/       # Десктопний клієнт
│   ├── ui/
│   │   ├── login_window.py
│   │   ├── main_window.py
│   │   ├── create_post.py
│   │   ├── messaging_window.py
│   │   └── style.py
│   ├── main.py
│   ├── api_client.py
│   └── README.md
│
└── web_flask/               # Веб-клієнт (Flask)
    ├── templates/
    │   ├── base.html
    │   ├── login.html
    │   ├── register.html
    │   ├── feed.html
    │   ├── create_post.html
    │   ├── comments.html
    │   ├── messages.html
    │   ├── chat.html
    │   └── profile.html
    ├── static/
    │   ├── css/
    │   │   └── style.css
    │   └── js/
    │       └── main.js
    ├── app.py
    ├── requirements.txt
    ├── start.py
    └── README.md
```

## 🚀 Швидкий старт

### ⚡ Автоматичне встановлення та запуск (Рекомендується)

**Найпростіший спосіб - запустіть один скрипт, який все встановить і запустить:**

```powershell
# З кореневої директорії проекту
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process -Force
.\SETUP_AND_RUN_COMPLETE.ps1
```

Цей скрипт автоматично:
1. ✓ Встановить Python залежності (PyQt6, Flask, requests)
2. ✓ Встановить C++ залежності (crow, sqlite3, nlohmann-json через vcpkg)
3. ✓ Встановить CMake та знайде MSVC
4. ✓ Скомпілює C++ сервер
5. ✓ Проведе всі тести

**Після встановлення запустіть все одразу:**

```powershell
.\start_all_components.ps1
```

Це стартує всі три компоненти в окремих вікнах:
- C++ Server на порту 18080
- Flask Web Client на порту 5000
- PyQt6 Desktop Client

---

### 1. Запуск бек-енду (C++) - Ручний спосіб

```powershell
cd server_cpp

# Встановлення залежностей через vcpkg
vcpkg install crow sqlite3 nlohmann-json

# Збірка
mkdir build
cd build
cmake .. -DCMAKE_TOOLCHAIN_FILE=[шлях до vcpkg]/scripts/buildsystems/vcpkg.cmake
cmake --build .

# Запуск
.\server.exe
```

Сервер запуститься на `http://127.0.0.1:18080`

### 2. Запуск десктопного клієнта

```powershell
cd desktop_client_py

# Встановлення залежностей
pip install PyQt6 requests

# Запуск
python main.py
```

### 3. Запуск веб-клієнта

```powershell
cd web_flask

# Встановлення залежностей
pip install -r requirements.txt

# Запуск
python app.py
# або
python start.py
# або
.\start_web.ps1
```

Веб-клієнт буде доступний на `http://127.0.0.1:5000`

### 4. Запуск всього проекту одночасно

```powershell
# З кореневої директорії проекту
.\start_web_platform.ps1
```

Цей скрипт автоматично запустить:
- C++ сервер на порту 18080
- Flask веб-додаток на порту 5000

## 🔧 Технології

### Бек-енд:
- **C++17** - мова програмування
- **Crow** - веб-фреймворк
- **SQLite3** - база даних
- **nlohmann/json** - робота з JSON

### Десктопний клієнт:
- **Python 3.8+**
- **PyQt6** - GUI фреймворк
- **requests** - HTTP клієнт

### Веб-клієнт:
- **Python 3.8+**
- **Flask** - веб-фреймворк
- **Flask-Session** - управління сесіями
- **requests** - HTTP клієнт
- **HTML5/CSS3/JavaScript** - фронтенд
- **Jinja2** - шаблонізатор
- **requests** - HTTP клієнт

## 📡 API Endpoints

### Автентифікація:
- `POST /api/register` - реєстрація
- `POST /api/login` - вхід

### Пости:
- `GET /api/posts` - список всіх постів
- `POST /api/posts` - створення поста
- `GET /api/posts/<id>` - один пост
- `DELETE /api/posts/<id>` - видалення

### Коментарі:
- `GET /api/posts/<id>/comments` - коментарі до поста
- `POST /api/posts/<id>/comments` - додати коментар

### Статика:
- `GET /uploads/<filename>` - зображення

## 💾 База даних

SQLite база з трьома таблицями:

### users
- id (PRIMARY KEY)
- username (UNIQUE)
- password_hash

### posts
- id (PRIMARY KEY)
- user_id (FOREIGN KEY)
- content_text
- image_path
- created_at

### comments
- id (PRIMARY KEY)
- post_id (FOREIGN KEY)
- user_id (FOREIGN KEY)
- comment_text
- created_at

## ✨ Функціональність

### Реалізовано:
- ✅ Реєстрація та вхід користувачів
- ✅ Хешування паролів
- ✅ Створення постів з текстом та зображеннями
- ✅ Перегляд стрічки новин
- ✅ Додавання коментарів
- ✅ Завантаження та відображення зображень
- ✅ GUI десктопний клієнт
- ✅ Веб-інтерфейс

## 📝 Примітки

- Сервер підтримує CORS для роботи з клієнтами
- Зображення зберігаються локально в папці `uploads/`
- Паролі хешуються перед збереженням

## 📖 Детальна документація

Кожен компонент має власний README з детальними інструкціями:
- [Бек-енд README](server_cpp/README.md)
- [Десктопний клієнт README](desktop_client_py/README.md)
- [Веб-клієнт README](web_client_py/README.md)
