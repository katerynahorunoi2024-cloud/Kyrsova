cmake_minimum_required(VERSION 3.15)
project(SocialMediaServer)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Знайти залежності
find_package(Crow CONFIG REQUIRED)
find_package(asio CONFIG REQUIRED)
find_package(nlohmann_json CONFIG REQUIRED)
find_package(unofficial-sqlite3 CONFIG REQUIRED)

# Створити виконуваний файл
add_executable(server 
    src/main.cpp 
    src/database.cpp 
    src/user_handler.cpp 
    src/post_handler.cpp
    src/messaging_handler.cpp
    src/utils.cpp
)

# Підключити бібліотеки
target_link_libraries(server 
    PRIVATE 
    Crow::Crow
    asio::asio
    nlohmann_json::nlohmann_json 
    unofficial::sqlite3::sqlite3
)

# Windows специфічні бібліотеки
if(WIN32)
    target_link_libraries(server PRIVATE 
        ws2_32
        winmm
        mswsock
        advapi32
    )
endif()

# Налаштування для MSVC
if(MSVC)
    target_compile_options(server PRIVATE /W4 /WX-)
endif()
