# Архітектура проекту

## 📐 Загальна архітектура

Проект побудований за клієнт-серверною архітектурою з RESTful API.

```
┌─────────────────────────────────────────────────────────────┐
│                        Presentation Layer                    │
├─────────────────────────┬───────────────────────────────────┤
│   Desktop Client (GUI)  │     Web Client (Browser)          │
│       PyQt6             │          Flask + HTML             │
└────────────┬────────────┴──────────────┬────────────────────┘
             │                           │
             │      HTTP/REST API        │
             │      (JSON over HTTP)     │
             │                           │
┌────────────▼───────────────────────────▼────────────────────┐
│                     Application Layer                        │
│                    C++ REST API Server                       │
│                     (Crow Framework)                         │
├──────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ User Handler │  │ Post Handler │  │  Auth Utils  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────┬─────────────────────────────────────────────────┘
             │
             │      SQLite3 API
             │
┌────────────▼─────────────────────────────────────────────────┐
│                        Data Layer                            │
│                      SQLite Database                         │
├──────────────────────────────────────────────────────────────┤
│  ┌───────┐      ┌───────┐      ┌──────────┐                │
│  │ Users │      │ Posts │      │ Comments │                │
│  └───────┘      └───────┘      └──────────┘                │
└──────────────────────────────────────────────────────────────┘
             │
             │      File System
             │
┌────────────▼─────────────────────────────────────────────────┐
│                    Storage Layer                             │
│                  uploads/ (Images)                           │
└──────────────────────────────────────────────────────────────┘
```

## 🔄 Потік даних

### 1. Автентифікація користувача

```
Client → POST /api/register {username, password}
         ↓
      Server: hash_password()
         ↓
      Database: INSERT INTO users
         ↓
      Server → Response {status, user_id}
         ↓
      Client: зберегти user_id
```

### 2. Створення поста з зображенням

```
Client → Вибір файлу через QFileDialog/HTML form
         ↓
      Client → POST /api/posts (multipart/form-data)
               {user_id, content_text, image}
         ↓
      Server: збереження файлу в uploads/
         ↓
      Database: INSERT INTO posts
         ↓
      Server → Response {status, post_id}
         ↓
      Client: оновлення UI
```

### 3. Завантаження стрічки

```
Client → GET /api/posts
         ↓
      Server → SELECT * FROM posts JOIN users
         ↓
      Server → JSON array of posts
         ↓
      Client: відображення постів
         ↓
      Client → GET /uploads/{image_path} (для кожного зображення)
         ↓
      Server → Image binary data
         ↓
      Client: відображення зображення
```

## 🗄️ Модель даних

### ER-діаграма

```
┌─────────────┐
│    Users    │
├─────────────┤
│ id (PK)     │◄─────┐
│ username    │      │
│ password_   │      │
│   hash      │      │
└─────────────┘      │
                     │ user_id (FK)
                     │
┌─────────────┐      │
│    Posts    │      │
├─────────────┤      │
│ id (PK)     │◄─────┼──────┐
│ user_id (FK)├──────┘      │
│ content_text│             │
│ image_path  │             │
│ created_at  │             │
└─────────────┘             │ post_id (FK)
                            │
┌─────────────┐             │
│  Comments   │             │
├─────────────┤             │
│ id (PK)     │             │
│ post_id (FK)├─────────────┘
│ user_id (FK)├──────┐
│ comment_text│      │
│ created_at  │      │
└─────────────┘      │
                     │
         ┌───────────┘
         │
         └──────► Users.id
```

## 🔐 Безпека

### Хешування паролів

```cpp
// Процес хешування
Password (plaintext)
    ↓
Generate Random Salt (16 bytes)
    ↓
Hash = SHA256(password + salt)
    ↓
Store: "salt:hash" в БД
```

### Перевірка пароля

```cpp
// Процес верифікації
Input Password
    ↓
Extract Salt from stored hash
    ↓
Compute Hash = SHA256(input + salt)
    ↓
Compare with stored hash
    ↓
Return true/false
```

## 📡 API Endpoints

### Структура REST API

```
/api
├── /register (POST)
│   Request: {username, password}
│   Response: {status, user_id}
│
├── /login (POST)
│   Request: {username, password}
│   Response: {status, user_id, username}
│
├── /posts
│   ├── GET - список всіх постів
│   │   Response: [{id, user_id, username, content_text, image_path, created_at}, ...]
│   │
│   ├── POST - створення поста
│   │   Request: multipart/form-data {user_id, content_text, image}
│   │   Response: {status, post_id}
│   │
│   ├── /<id> GET - конкретний пост
│   │   Response: {id, user_id, username, content_text, image_path, created_at}
│   │
│   ├── /<id> DELETE - видалення поста
│   │   Response: {status, message}
│   │
│   └── /<id>/comments
│       ├── GET - коментарі до поста
│       │   Response: [{id, post_id, user_id, username, comment_text, created_at}, ...]
│       │
│       └── POST - додати коментар
│           Request: {user_id, comment_text}
│           Response: {status, comment_id}
│
└── /uploads/<filename> (GET)
    Response: binary image data
```

## 🎨 UI компоненти

### Desktop Client (PyQt6)

```
Application Entry Point (main.py)
    ↓
LoginWindow
    ├─► on_register() → API.register()
    ├─► on_login() → API.login()
    └─► login_success signal → MainWindow
                                    ↓
                              MainWindow
                                    ├─► load_posts() → API.get_posts()
                                    │       └─► PostWidget (для кожного поста)
                                    │               ├─► Зображення
                                    │               ├─► Коментарі
                                    │               └─► Додати коментар
                                    │
                                    └─► create_post → CreatePostWindow
                                                          ├─► Вибір зображення
                                                          └─► API.create_post()
```

### Web Client (Flask)

```
app.py
├─► route: /
│   └─► GET /api/posts
│       └─► render index.html
│
├─► route: /login
│   ├─► GET → render login.html
│   └─► POST → API.login() → session['user_id']
│
└─► route: /register
    └─► POST → API.register()

Templates (Jinja2)
├─► base.html (базовий layout)
├─► index.html (стрічка постів)
└─► login.html (форма входу/реєстрації)
```

## 🔧 Технічні деталі

### C++ Бек-енд

**Основні компоненти:**

1. **main.cpp** - ініціалізація сервера
   - Створення Crow додатку
   - Підключення до БД
   - Реєстрація роутів
   - Запуск сервера на порту 18080

2. **database.cpp** - Data Access Layer
   - CRUD операції для користувачів
   - CRUD операції для постів
   - CRUD операції для коментарів
   - SQLite3 prepared statements

3. **user_handler.cpp** - User API
   - Реєстрація (хешування пароля)
   - Автентифікація (перевірка хеша)
   - JSON серіалізація/десеріалізація

4. **post_handler.cpp** - Posts API
   - Створення поста (з multipart/form-data)
   - Збереження файлів
   - Отримання постів з JOIN
   - Видалення постів

### Python Desktop Client

**Основні класи:**

1. **ApiClient** - HTTP клієнт
   - Методи для всіх API endpoints
   - Обробка multipart/form-data
   - Формування URL для зображень

2. **LoginWindow** - автентифікація
   - QLineEdit для username/password
   - Signal/Slot механізм
   - Валідація введення

3. **MainWindow** - головне вікно
   - QScrollArea для стрічки
   - Динамічне створення PostWidget
   - Оновлення UI

4. **PostWidget** - віджет поста
   - Відображення тексту та зображення
   - Завантаження та відображення коментарів
   - Додавання нових коментарів

### Python Web Client

**Flask маршрути:**

1. **/** - головна сторінка
   - GET запит до API
   - Рендеринг з Jinja2
   - Передача даних у template

2. **/login** - автентифікація
   - Flask session
   - POST обробка форми
   - Flash messages

3. **Jinja2 templates**
   - Успадкування шаблонів
   - Цикли for для постів
   - Умовна логіка if/else

## 📊 Діаграма послідовності (Створення поста)

```
User         Desktop Client      C++ Server        Database       File System
 │                │                   │                │                │
 │──enter text───►│                   │                │                │
 │──select image─►│                   │                │                │
 │──click publish►│                   │                │                │
 │                │──POST /api/posts─►│                │                │
 │                │  (multipart)      │                │                │
 │                │                   │──save image───►│                │
 │                │                   │                │                ▼
 │                │                   │                │           uploads/img.jpg
 │                │                   │──INSERT post──►│                │
 │                │                   │                ▼                │
 │                │                   │          posts table            │
 │                │◄─{post_id}────────│                │                │
 │◄─success msg───│                   │                │                │
 │                │──GET /api/posts──►│                │                │
 │                │                   │──SELECT posts─►│                │
 │                │◄─[posts array]────│◄───────────────│                │
 │                │                   │                │                │
 │◄─updated feed──│                   │                │                │
```

## 🔄 Життєвий цикл запиту

1. **Клієнт** ініціює HTTP запит
2. **Crow** приймає запит і викликає відповідний handler
3. **Handler** парсить JSON/multipart-data
4. **Валідація** даних (перевірка обов'язкових полів)
5. **Database** виконує SQL запит через prepared statement
6. **Обробка результату** (серіалізація в JSON)
7. **Відповідь** повертається клієнту з HTTP статусом
8. **Клієнт** оновлює UI на основі відповіді

## 💡 Ключові принципи дизайну

1. **Separation of Concerns** - розділення логіки на handlers
2. **RESTful API** - стандартизовані endpoints
3. **MVC Pattern** - в десктопному клієнті
4. **Template Pattern** - Jinja2 в веб-клієнті
5. **Single Responsibility** - кожен клас/функція має одну відповідальність
