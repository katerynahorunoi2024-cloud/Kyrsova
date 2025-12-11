#include "messaging_handler.h"
#include <nlohmann/json.hpp>

using json = nlohmann::json;

// Допоміжна функція для додавання CORS заголовків
static void add_cors_headers(crow::response& res) {
    res.add_header("Access-Control-Allow-Origin", "*");
    res.add_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS");
    res.add_header("Access-Control-Allow-Headers", "*, Content-Type, Authorization, X-Requested-With");
    res.add_header("Access-Control-Max-Age", "3600");
}

void setup_like_routes(crow::SimpleApp& app, Database& db) {
    // POST /api/posts/<id>/like - Додати лайк до поста
    CROW_ROUTE(app, "/api/posts/<int>/like").methods("POST"_method)
    ([&db](const crow::request& req, int post_id) {
        try {
            auto body = json::parse(req.body);
            int user_id = body.value("user_id", 0);

            if (user_id <= 0) {
                json response = {
                    {"status", "error"},
                    {"message", "Відсутній user_id"}
                };
                auto res = crow::response(400, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            }

            // Перевіряємо чи користувач вже поставив лайк цьому посту
            if (db.has_user_liked(post_id, user_id)) {
                json response = {
                    {"status", "error"},
                    {"message", "Користувач вже поставив лайк цьому посту"}
                };
                auto res = crow::response(400, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            }

            // Додаємо лайк через метод бази даних
            bool success = db.like_post(post_id, user_id);

            if (success) {
                int likes_count = db.get_likes_count(post_id);
                json response = {
                    {"status", "success"},
                    {"likes_count", likes_count},
                    {"user_liked", true}
                };
                auto res = crow::response(200, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            } else {
                json response = {
                    {"status", "error"},
                    {"message", "Failed to like post"}
                };
                auto res = crow::response(500, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            }
        } catch (const std::exception& e) {
            json response = {
                {"status", "error"},
                {"message", e.what()}
            };
            auto res = crow::response(400, response.dump());
            res.add_header("Content-Type", "application/json");
            add_cors_headers(res);
            return res;
        }
    });

    // POST /api/posts/<id>/unlike - Видалити лайк з поста
    CROW_ROUTE(app, "/api/posts/<int>/unlike").methods("POST"_method)
    ([&db](const crow::request& req, int post_id) {
        try {
            auto body = json::parse(req.body);
            int user_id = body.value("user_id", 0);

            if (user_id <= 0) {
                json response = {
                    {"status", "error"},
                    {"message", "Відсутній user_id"}
                };
                auto res = crow::response(400, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            }

            // Перевіряємо чи користувач поставив лайк цьому посту
            if (!db.has_user_liked(post_id, user_id)) {
                json response = {
                    {"status", "error"},
                    {"message", "User hasn't liked this post"}
                };
                auto res = crow::response(400, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            }

            bool success = db.unlike_post(post_id, user_id);

            if (success) {
                int likes_count = db.get_likes_count(post_id);
                json response = {
                    {"status", "success"},
                    {"likes_count", likes_count},
                    {"user_liked", false}
                };
                auto res = crow::response(200, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            } else {
                json response = {
                    {"status", "error"},
                    {"message", "Failed to unlike post"}
                };
                auto res = crow::response(500, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            }
        } catch (const std::exception& e) {
            json response = {
                {"status", "error"},
                {"message", e.what()}
            };
            auto res = crow::response(400, response.dump());
            res.add_header("Content-Type", "application/json");
            add_cors_headers(res);
            return res;
        }
    });

    // GET /api/posts/<id>/likes - Get likes count and user like status
    CROW_ROUTE(app, "/api/posts/<int>/likes").methods("GET"_method)
    ([&db](const crow::request& req, int post_id) {
        try {
            // Get user_id from query parameter
            std::string user_id_str = req.url_params.get("user_id") ? req.url_params.get("user_id") : "0";
            int user_id = std::stoi(user_id_str);

            int likes_count = db.get_likes_count(post_id);
            auto user_likes = db.get_post_likes(post_id);

            json response = {
                {"status", "success"},
                {"likes_count", likes_count},
                {"user_likes", user_likes}
            };
            auto res = crow::response(200, response.dump());
            res.add_header("Content-Type", "application/json");
            add_cors_headers(res);
            return res;
        } catch (const std::exception& e) {
            json response = {
                {"status", "error"},
                {"message", e.what()}
            };
            auto res = crow::response(500, response.dump());
            res.add_header("Content-Type", "application/json");
            add_cors_headers(res);
            return res;
        }
    });

    // OPTIONS routes for CORS preflight requests
    CROW_ROUTE(app, "/api/posts/<int>/like").methods("OPTIONS"_method)
    ([](int) {
        auto res = crow::response(204);
        add_cors_headers(res);
        return res;
    });

    CROW_ROUTE(app, "/api/posts/<int>/unlike").methods("OPTIONS"_method)
    ([](int) {
        auto res = crow::response(204);
        add_cors_headers(res);
        return res;
    });

    CROW_ROUTE(app, "/api/posts/<int>/likes").methods("OPTIONS"_method)
    ([](int) {
        auto res = crow::response(204);
        add_cors_headers(res);
        return res;
    });
}

void setup_messaging_routes(crow::SimpleApp& app, Database& db) {
    // GET /api/users - Get all users
    CROW_ROUTE(app, "/api/users").methods("GET"_method)
    ([&db]() {
        try {
            auto users = db.get_all_users();
            json response = json::array();

            for (const auto& user : users) {
                json user_json = {
                    {"id", user.id},
                    {"username", user.username}
                };
                response.push_back(user_json);
            }

            auto res = crow::response(200, response.dump());
            res.add_header("Content-Type", "application/json");
            add_cors_headers(res);
            return res;
        } catch (const std::exception& e) {
            json response = {
                {"status", "error"},
                {"message", e.what()}
            };
            auto res = crow::response(500, response.dump());
            res.add_header("Content-Type", "application/json");
            add_cors_headers(res);
            return res;
        }
    });

    // POST /api/messages - Send a message
    CROW_ROUTE(app, "/api/messages").methods("POST"_method)
    ([&db](const crow::request& req) {
        try {
            auto body = json::parse(req.body);
            int sender_id = body.value("sender_id", 0);
            int receiver_id = body.value("receiver_id", 0);
            std::string message_text = body.value("message_text", "");

            if (sender_id <= 0 || receiver_id <= 0 || message_text.empty()) {
                json response = {
                    {"status", "error"},
                    {"message", "Missing required fields"}
                };
                auto res = crow::response(400, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            }

            int message_id = db.create_message(sender_id, receiver_id, message_text);

            if (message_id > 0) {
                json response = {
                    {"status", "success"},
                    {"message_id", message_id}
                };
                auto res = crow::response(200, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            } else {
                json response = {
                    {"status", "error"},
                    {"message", "Failed to send message"}
                };
                auto res = crow::response(500, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            }
        } catch (const std::exception& e) {
            json response = {
                {"status", "error"},
                {"message", e.what()}
            };
            auto res = crow::response(400, response.dump());
            res.add_header("Content-Type", "application/json");
            add_cors_headers(res);
            return res;
        }
    });

    // GET /api/messages/<user1_id>/<user2_id> - Get messages between two users
    CROW_ROUTE(app, "/api/messages/<int>/<int>").methods("GET"_method)
    ([&db](int user_id1, int user_id2) {
        try {
            auto messages = db.get_messages(user_id1, user_id2);
            json response = json::array();

            for (const auto& msg : messages) {
                json msg_json = {
                    {"id", msg.id},
                    {"sender_id", msg.sender_id},
                    {"receiver_id", msg.receiver_id},
                    {"sender_username", msg.sender_username},
                    {"message_text", msg.message_text},
                    {"created_at", msg.created_at}
                };
                response.push_back(msg_json);
            }

            auto res = crow::response(200, response.dump());
            res.add_header("Content-Type", "application/json");
            add_cors_headers(res);
            return res;
        } catch (const std::exception& e) {
            json response = {
                {"status", "error"},
                {"message", e.what()}
            };
            auto res = crow::response(500, response.dump());
            res.add_header("Content-Type", "application/json");
            add_cors_headers(res);
            return res;
        }
    });

    // OPTIONS routes for CORS preflight requests
    CROW_ROUTE(app, "/api/users").methods("OPTIONS"_method)
    ([]() {
        auto res = crow::response(204);
        add_cors_headers(res);
        return res;
    });

    CROW_ROUTE(app, "/api/messages").methods("OPTIONS"_method)
    ([]() {
        auto res = crow::response(204);
        add_cors_headers(res);
        return res;
    });

    CROW_ROUTE(app, "/api/messages/<int>/<int>").methods("OPTIONS"_method)
    ([](int, int) {
        auto res = crow::response(204);
        add_cors_headers(res);
        return res;
    });
}
