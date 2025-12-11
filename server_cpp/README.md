# Бек-енд сервер на C++

Соціальна медіа-платформа - серверна частина.

## Залежності

- **C++17** або новіший
- **CMake** 3.15+
- **Crow** - C++ micro web framework (https://github.com/CrowCpp/Crow)
- **nlohmann/json** - JSON для C++ (https://github.com/nlohmann/json)
- **SQLite3** - бібліотека для роботи з БД
- **bcrypt** - для хешування паролів (можна використати `libbcrypt`)

## Встановлення залежностей

### Windows (з використанням vcpkg):
```powershell
git clone https://github.com/Microsoft/vcpkg.git
cd vcpkg
.\bootstrap-vcpkg.bat
.\vcpkg install crow sqlite3 nlohmann-json
```

### Linux (Ubuntu/Debian):
```bash
sudo apt-get install libsqlite3-dev
# Crow та nlohmann/json можна завантажити як header-only бібліотеки
```

## Структура файлів

- `src/main.cpp` - точка входу, запуск сервера
- `src/database.h/cpp` - робота з базою даних SQLite
- `src/user_handler.h/cpp` - API для автентифікації користувачів
- `src/post_handler.h/cpp` - API для постів та коментарів
- `src/utils.h` - допоміжні функції (хешування паролів)
- `uploads/` - папка для завантажених зображень
- `database.sqlite` - файл бази даних

## Збірка

### Використання CMake:

Створіть файл `CMakeLists.txt`:
```cmake
cmake_minimum_required(VERSION 3.15)
project(SocialMediaServer)

set(CMAKE_CXX_STANDARD 17)

find_package(unofficial-crow CONFIG REQUIRED)
find_package(nlohmann_json CONFIG REQUIRED)
find_package(SQLite3 REQUIRED)

add_executable(server 
    src/main.cpp 
    src/database.cpp 
    src/user_handler.cpp 
    src/post_handler.cpp
)

target_link_libraries(server 
    PRIVATE unofficial::crow::crow 
    nlohmann_json::nlohmann_json 
    SQLite::SQLite3
)
```

Збірка:
```powershell
mkdir build
cd build
cmake .. -DCMAKE_TOOLCHAIN_FILE=[шлях до vcpkg]/scripts/buildsystems/vcpkg.cmake
cmake --build .
```

### Альтернативна компіляція (простий варіант):

Якщо у вас встановлені всі header-only бібліотеки та SQLite3:

```powershell
g++ -std=c++17 -Iinclude src/*.cpp -lsqlite3 -lpthread -o server
```

## Запуск

```powershell
cd server_cpp
.\server.exe  # Windows
# або
./server      # Linux
```

Сервер запуститься на порті **18080**.

## API Ендпоінти

### Автентифікація:
- `POST /api/register` - реєстрація користувача
- `POST /api/login` - вхід в систему

### Пости:
- `POST /api/posts` - створення нового поста
- `GET /api/posts` - отримання всіх постів
- `GET /api/posts/<id>` - отримання конкретного поста
- `DELETE /api/posts/<id>` - видалення поста

### Коментарі:
- `POST /api/posts/<id>/comments` - додавання коментаря
- `GET /api/posts/<id>/comments` - отримання коментарів до поста

### Статичні файли:
- `GET /uploads/<filename>` - отримання зображення

## Примітки

Для повноцінної роботи bcrypt потрібно підключити відповідну бібліотеку. У цьому проекті реалізовано заглушки в `utils.h`, які необхідно замінити на реальну імплементацію хешування.

Альтернатива: можна використати `openssl` для хешування (SHA-256 + salt).
