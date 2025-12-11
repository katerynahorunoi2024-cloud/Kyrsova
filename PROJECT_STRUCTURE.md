# Повний список файлів проекту

## 📁 Структура проекту

```
social_media_platform/
│
├── 📄 README.md                    # Головна документація
├── 📄 ARCHITECTURE.md              # Опис архітектури
├── 📄 SETUP_GUIDE.md               # Інструкції по встановленню
├── 📄 FAQ.md                       # Часті питання
├── 📄 .gitignore                   # Git ignore файл
├── 📄 start_all.ps1                # Скрипт запуску всіх компонентів
├── 📄 test_api.ps1                 # Скрипт тестування API
├── 📄 install_dependencies.ps1    # Скрипт встановлення Python залежностей
│
├── 📂 server_cpp/                  # C++ бек-енд сервер
│   ├── 📂 src/
│   │   ├── 📄 main.cpp             # Головний файл сервера
│   │   ├── 📄 database.h           # Заголовок для роботи з БД
│   │   ├── 📄 database.cpp         # Реалізація роботи з БД
│   │   ├── 📄 user_handler.h       # Заголовок обробників користувачів
│   │   ├── 📄 user_handler.cpp     # Реалізація обробників користувачів
│   │   ├── 📄 post_handler.h       # Заголовок обробників постів
│   │   ├── 📄 post_handler.cpp     # Реалізація обробників постів
│   │   ├── 📄 utils.h              # Заголовок допоміжних функцій
│   │   ├── 📄 utils.cpp            # Реалізація допоміжних функцій
│   │   ├── 📄 json.hpp             # Placeholder для nlohmann/json
│   │   └── 📄 crow_all.h           # Placeholder для Crow
│   ├── 📂 uploads/
│   │   └── 📄 .gitkeep             # Placeholder для Git
│   ├── 📄 CMakeLists.txt           # Файл збірки CMake
│   └── 📄 README.md                # Документація бек-енду
│
├── 📂 desktop_client_py/           # Python десктопний клієнт
│   ├── 📂 ui/
│   │   ├── 📄 __init__.py          # Ініціалізація модуля
│   │   ├── 📄 login_window.py      # Вікно входу/реєстрації
│   │   ├── 📄 main_window.py       # Головне вікно зі стрічкою
│   │   └── 📄 create_post.py       # Вікно створення поста
│   ├── 📄 main.py                  # Точка входу
│   ├── 📄 api_client.py            # HTTP клієнт для API
│   ├── 📄 requirements.txt         # Python залежності
│   └── 📄 README.md                # Документація клієнта
│
└── 📂 web_client_py/               # Python веб-клієнт
    ├── 📂 templates/
    │   ├── 📄 base.html            # Базовий шаблон
    │   ├── 📄 index.html           # Головна сторінка (стрічка)
    │   └── 📄 login.html           # Сторінка входу/реєстрації
    ├── 📂 static/
    │   └── 📄 style.css            # CSS стилі
    ├── 📄 app.py                   # Flask застосунок
    ├── 📄 requirements.txt         # Python залежності
    └── 📄 README.md                # Документація веб-клієнта
```

## 📊 Статистика проекту

### Загальна кількість файлів: 38

### Розподіл по типах:
- **C++ файли**: 10 (.cpp, .h)
- **Python файли**: 8 (.py)
- **HTML файли**: 3 (.html)
- **CSS файли**: 1 (.css)
- **Конфігураційні**: 3 (CMakeLists.txt, requirements.txt)
- **Документація**: 9 (.md)
- **Скрипти**: 3 (.ps1)
- **Інші**: 1 (.gitignore, .gitkeep)

### Розподіл по компонентах:
- **Бек-енд (C++)**: 12 файлів
- **Десктопний клієнт (Python)**: 7 файлів
- **Веб-клієнт (Python)**: 7 файлів
- **Документація та скрипти**: 12 файлів

## 🎯 Основні файли для розуміння проекту

### Обов'язкові для читання:
1. **README.md** - загальний огляд
2. **ARCHITECTURE.md** - архітектура системи
3. **SETUP_GUIDE.md** - як запустити проект

### Бек-енд (C++):
1. **src/main.cpp** - запуск сервера
2. **src/database.cpp** - робота з БД
3. **src/post_handler.cpp** - API постів

### Десктопний клієнт:
1. **main.py** - точка входу
2. **api_client.py** - HTTP клієнт
3. **ui/main_window.py** - головний UI

### Веб-клієнт:
1. **app.py** - Flask роути
2. **templates/index.html** - головна сторінка
3. **static/style.css** - стилі

## 🔧 Допоміжні скрипти

### start_all.ps1
Автоматичний запуск сервера та клієнтів у окремих вікнах PowerShell.

**Використання:**
```powershell
.\start_all.ps1
```

### test_api.ps1
Тестування API endpoints через HTTP запити.

**Використання:**
```powershell
.\test_api.ps1
```

### install_dependencies.ps1
Встановлення всіх Python залежностей для обох клієнтів.

**Використання:**
```powershell
.\install_dependencies.ps1
```

## 📝 Файли документації

1. **README.md** - загальний опис проекту
2. **ARCHITECTURE.md** - детальна архітектура
3. **SETUP_GUIDE.md** - інструкції по встановленню
5. **server_cpp/README.md** - документація бек-енду
6. **desktop_client_py/README.md** - документація десктопного клієнта
7. **web_client_py/README.md** - документація веб-клієнта

## 🗂️ Конфігураційні файли

### server_cpp/CMakeLists.txt
Конфігурація збірки C++ проекту з CMake.

**Залежності:**
- Crow framework
- nlohmann/json
- SQLite3

### desktop_client_py/requirements.txt
```
PyQt6>=6.4.0
requests>=2.28.0
```

### web_client_py/requirements.txt
```
Flask>=2.3.0
requests>=2.28.0
```

### .gitignore
Файли та папки, які не потрібно додавати в Git:
- Compiled files (*.exe, *.o)
- Build directories
- Python cache
- Database files
- Uploaded images

## 🎨 Frontend файли

### HTML Templates (Jinja2):
1. **base.html** - базовий layout з header/footer
2. **index.html** - стрічка новин
3. **login.html** - форма автентифікації

### CSS:
1. **style.css** - всі стилі для веб-клієнта

## 🔐 Безпека

Файли, які містять хешування та безпеку:
- **src/utils.h/cpp** - хешування паролів
- **src/user_handler.cpp** - автентифікація

## 💾 Дані

### База даних:
- **database.sqlite** - створюється автоматично
- Структура визначена в **src/database.cpp**

### Завантажені файли:
- **uploads/** - зберігаються зображення постів

## 📦 Залежності

### C++ бібліотеки (зовнішні):
- **Crow** - веб-фреймворк
- **nlohmann/json** - JSON парсер
- **SQLite3** - база даних

### Python бібліотеки (зовнішні):
- **PyQt6** - GUI фреймворк
- **Flask** - веб-фреймворк
- **requests** - HTTP клієнт

## 🚀 Швидкий старт

### Мінімальний набір команд:

```powershell
# 1. Встановити Python залежності
.\install_dependencies.ps1

# 2. Зібрати C++ сервер
cd server_cpp
mkdir build; cd build
cmake .. -DCMAKE_TOOLCHAIN_FILE=[vcpkg_path]/scripts/buildsystems/vcpkg.cmake
cmake --build .
cd ../..

# 3. Запустити все
.\start_all.ps1
```

## 📊 Розміри коду (приблизно)

- **C++ код**: ~1500 рядків
- **Python код**: ~1000 рядків
- **HTML/CSS**: ~500 рядків
- **Документація**: ~2000 рядків
- **Всього**: ~5000 рядків коду та документації

## ✅ Чек-лист файлів

### Бек-енд ✓
- [x] main.cpp
- [x] database.h/cpp
- [x] user_handler.h/cpp
- [x] post_handler.h/cpp
- [x] utils.h/cpp
- [x] CMakeLists.txt
- [x] README.md

### Десктопний клієнт ✓
- [x] main.py
- [x] api_client.py
- [x] ui/login_window.py
- [x] ui/main_window.py
- [x] ui/create_post.py
- [x] requirements.txt
- [x] README.md

### Веб-клієнт ✓
- [x] app.py
- [x] templates/base.html
- [x] templates/index.html
- [x] templates/login.html
- [x] static/style.css
- [x] requirements.txt
- [x] README.md

### Документація ✓
- [x] README.md
- [x] ARCHITECTURE.md
- [x] SETUP_GUIDE.md
- [x] FAQ.md
- [x] .gitignore

### Скрипти ✓
- [x] start_all.ps1
- [x] test_api.ps1
- [x] install_dependencies.ps1

## 🎓 Для курсової роботи

Цей проект містить:
- ✅ Повний вихідний код
- ✅ Детальну документацію
- ✅ Інструкції по запуску
- ✅ Архітектурні діаграми
- ✅ Скрипти для демонстрації
- ✅ Коментарі українською мовою