#include <crow.h>
#include "database.h"
#include "user_handler.h"
#include "post_handler.h"
#include "messaging_handler.h"
#include <fstream>
#include <iostream>
#include <filesystem>

namespace fs = std::filesystem;

int main() {
    try {
        crow::SimpleApp app;
        
        if (!fs::exists("uploads")) {
            fs::create_directory("uploads");
            std::cout << "Директорія завантажень створена" << std::endl;
        }
        
        Database db("database.sqlite");
        if (!db.initialize()) {
            std::cerr << "Помилка ініціалізації БД" << std::endl;
            return 1;
        }

        std::cout << "БД ініціалізована успішно" << std::endl;

        setup_user_routes(app, db);
        setup_post_routes(app, db);
        setup_messaging_routes(app, db);
        setup_like_routes(app, db);

        // Глобальний обробник OPTIONS для задоволення CORS preflight запитів
        CROW_ROUTE(app, "/<path>").methods("OPTIONS"_method)
        ([](const crow::request& /*req*/, std::string /*path*/) {
            auto res = crow::response(204);
            res.add_header("Access-Control-Allow-Origin", "*");
            res.add_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS");
            res.add_header("Access-Control-Allow-Headers", "*, Content-Type, Authorization, X-Requested-With");
            res.add_header("Access-Control-Max-Age", "3600");
            return res;
        });

        // Роут для відправки статичних файлів (зображень)
        CROW_ROUTE(app, "/uploads/<string>")
        ([](const std::string& filename) {
            std::string filepath = "uploads/" + filename;
            std::ifstream file(filepath, std::ios::binary);
            
            if (!file) {
                auto response = crow::response(404);
                response.body = "{\"status\": \"error\", \"message\": \"Файл не знайдено\"}";
                response.add_header("Content-Type", "application/json");
                response.add_header("Access-Control-Allow-Origin", "*");
                response.add_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS");
                response.add_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-Requested-With, *");
                return response;
            }

            std::string content((std::istreambuf_iterator<char>(file)),
                               std::istreambuf_iterator<char>());
            file.close();

            crow::response res(200, content);
            
            if (filename.find(".jpg") != std::string::npos || 
                filename.find(".jpeg") != std::string::npos) {
                res.add_header("Content-Type", "image/jpeg");
            } else if (filename.find(".png") != std::string::npos) {
                res.add_header("Content-Type", "image/png");
            } else if (filename.find(".gif") != std::string::npos) {
                res.add_header("Content-Type", "image/gif");
            }

            // CORS заголовки для передачі статичних файлів
            res.add_header("Access-Control-Allow-Origin", "*");
            res.add_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS");
            res.add_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-Requested-With, *");
            return res;
        });

        std::cout << "Сервер запускається на порту 18080..." << std::endl;
        std::cout << "Відкрийте браузер: http://127.0.0.1:18080/api/posts" << std::endl;
        
        app.port(18080).multithreaded().run();
    } catch (const std::exception& e) {
        std::cerr << "Помилка: " << e.what() << std::endl;
        return 1;
    }
}
