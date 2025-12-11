#include "user_handler.h"
#include "utils.h"
#include <nlohmann/json.hpp>

using json = nlohmann::json;

// Допоміжна функція для додавання CORS заголовків
static void add_cors_headers(crow::response& res) {
    res.add_header("Access-Control-Allow-Origin", "*");
    res.add_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS");
    res.add_header("Access-Control-Allow-Headers", "*, Content-Type, Authorization, X-Requested-With");
    res.add_header("Access-Control-Max-Age", "3600");
}

void setup_user_routes(crow::SimpleApp& app, Database& db) {
    CROW_ROUTE(app, "/api/register").methods("POST"_method)
    ([&db](const crow::request& req) {
        try {
            auto body = json::parse(req.body);
            std::string username = body["username"];
            std::string password = body["password"];

            // Хешування пароля перед збереженням
            std::string password_hash = hash_password(password);

            int user_id = db.create_user(username, password_hash);
            
            if (user_id > 0) {
                json response = {
                    {"status", "success"},
                    {"user_id", user_id}
                };
                auto res = crow::response(200, response.dump());
                add_cors_headers(res);
                return res;
            } else {
                json response = {
                    {"status", "error"},
                    {"message", "Ім'я користувача вже існує або помилка БД"}
                };
                auto res = crow::response(400, response.dump());
                add_cors_headers(res);
                return res;
            }
        } catch (const std::exception& e) {
            json response = {
                {"status", "error"},
                {"message", e.what()}
            };
            auto res = crow::response(400, response.dump());
            add_cors_headers(res);
            return res;
        }
    });

    CROW_ROUTE(app, "/api/login").methods("POST"_method)
    ([&db](const crow::request& req) {
        try {
            auto body = json::parse(req.body);
            std::string username = body["username"];
            std::string password = body["password"];

            User* user = db.get_user_by_username(username);
            
            if (user && verify_password(password, user->password_hash)) {
                json response = {
                    {"status", "success"},
                    {"user_id", user->id},
                    {"username", user->username}
                };
                delete user;
                auto res = crow::response(200, response.dump());
                add_cors_headers(res);
                return res;
            } else {
                if (user) delete user;
                json response = {
                    {"status", "error"},
                    {"message", "Невірне ім'я користувача або пароль"}
                };
                auto res = crow::response(401, response.dump());
                add_cors_headers(res);
                return res;
            }
        } catch (const std::exception& e) {
            json response = {
                {"status", "error"},
                {"message", e.what()}
            };
            auto res = crow::response(400, response.dump());
            add_cors_headers(res);
            return res;
        }
    });

    // Маршрути OPTIONS для CORS preflight запитів
    CROW_ROUTE(app, "/api/register").methods("OPTIONS"_method)
    ([]() {
        auto res = crow::response(204);
        add_cors_headers(res);
        return res;
    });

    CROW_ROUTE(app, "/api/login").methods("OPTIONS"_method)
    ([]() {
        auto res = crow::response(204);
        add_cors_headers(res);
        return res;
    });
}
