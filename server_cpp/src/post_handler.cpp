#include "post_handler.h"
#include <nlohmann/json.hpp>
#include <fstream>
#include <random>
#include <sstream>
#include <filesystem>

using json = nlohmann::json;
namespace fs = std::filesystem;

// Допоміжна функція для додавання CORS заголовків
static void add_cors_headers(crow::response& res) {
    res.add_header("Access-Control-Allow-Origin", "*");
    res.add_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS");
    res.add_header("Access-Control-Allow-Headers", "*, Content-Type, Authorization, X-Requested-With");
    res.add_header("Access-Control-Max-Age", "3600");
}

std::string generate_random_filename(const std::string& extension) {
    std::random_device rd;
    std::mt19937 gen(rd());
    std::uniform_int_distribution<> dis(100000, 999999);
    
    auto now = std::chrono::system_clock::now();
    auto time = std::chrono::system_clock::to_time_t(now);
    
    std::stringstream ss;
    ss << time << "_" << dis(gen) << extension;
    return ss.str();
}

void setup_post_routes(crow::SimpleApp& app, Database& db) {
    // POST /api/posts - Створення нового поста (підтримує JSON та multipart)
    CROW_ROUTE(app, "/api/posts").methods("POST"_method)
    ([&db](const crow::request& req) {
        try {
            int user_id = 0;
            std::string content_text = "";
            std::string image_path = "";

            // Перевірка типу контенту multipart/form-data
            std::string content_type = req.get_header_value("Content-Type");
            
            if (content_type.find("multipart/form-data") != std::string::npos) {
                // Парсування multipart даних з файлом та параметрами запиту
                crow::multipart::message msg(req);
                
                std::cout << "DEBUG: Parsing multipart, total parts: " << msg.parts.size() << std::endl;
                
                // First try to get user_id and content_text from query parameters or multipart body
                auto user_id_param = req.url_params.get("user_id");
                auto content_text_param = req.url_params.get("content_text");
                
                std::string user_id_str = user_id_param ? std::string(user_id_param) : "";
                std::string content_text_str = content_text_param ? std::string(content_text_param) : "";
                
                if (!user_id_str.empty()) {
                    try {
                        user_id = std::stoi(user_id_str);
                        std::cout << "DEBUG: Got user_id from query: " << user_id << std::endl;
                    } catch (...) {
                        std::cout << "DEBUG: Failed to parse user_id from query: " << user_id_str << std::endl;
                    }
                }
                
                if (!content_text_str.empty()) {
                    content_text = content_text_str;
                    std::cout << "DEBUG: Got content_text from query: " << content_text << std::endl;
                }
                
                for (const auto& part : msg.parts) {
                    auto& headers = part.headers;
                    std::string part_name = "";
                    
                    std::cout << "DEBUG: Part body size: " << part.body.size() << " bytes" << std::endl;
                    std::cout << "DEBUG: Part headers:" << std::endl;
                    for (const auto& header : headers) {
                        if (!header.second.value.empty()) {
                            std::cout << "  " << header.first << ": " << header.second.value << std::endl;
                        } else {
                            std::cout << "  " << header.first << ": (empty)" << std::endl;
                        }
                    }
                    
                    // Extract name from Content-Disposition header
                    for (const auto& header : headers) {
                        if (header.first == "Content-Disposition") {
                            if (header.second.value.empty()) {
                                std::cout << "DEBUG: Content-Disposition value is empty!" << std::endl;
                                continue;
                            }
                            std::string disp = header.second.value;
                            std::cout << "DEBUG: Parsing Content-Disposition: " << disp << std::endl;
                            
                            // Look for name="..." parameter
                            size_t name_pos = disp.find("name=\"");
                            if (name_pos != std::string::npos) {
                                name_pos += 6;  // Skip 'name="'
                                size_t end_pos = disp.find("\"", name_pos);
                                if (end_pos != std::string::npos) {
                                    part_name = disp.substr(name_pos, end_pos - name_pos);
                                    std::cout << "DEBUG: Extracted part_name from name=: " << part_name << std::endl;
                                }
                            }
                            
                            // If no name found but has filename, it's a file
                            if (part_name.empty() && disp.find("filename=") != std::string::npos) {
                                part_name = "image";
                                std::cout << "DEBUG: Detected file upload (no name but has filename), treating as image" << std::endl;
                            }
                            
                            if (part_name.empty()) {
                                std::cout << "DEBUG: Failed to extract part_name from: " << disp << std::endl;
                            }
                        }
                    }
                    
                    if (part_name == "user_id") {
                        try {
                            user_id = std::stoi(part.body);
                            std::cout << "DEBUG: Set user_id to " << user_id << " from body: '" << part.body << "'" << std::endl;
                        } catch (...) {
                            user_id = 0;
                            std::cout << "DEBUG: Failed to parse user_id from body: '" << part.body << "'" << std::endl;
                        }
                    } else if (part_name == "content_text") {
                        content_text = part.body;
                        std::cout << "DEBUG: Set content_text to: '" << content_text << "'" << std::endl;
                    } else if (part_name == "image" || (part_name.empty() && part.body.size() > 100)) {
                        // Save the uploaded image
                        // If part_name is empty or "image", or body is large, treat it as image
                        std::cout << "DEBUG: Processing image part, body size: " << part.body.size() << ", part_name: '" << part_name << "'" << std::endl;
                        if (!part.body.empty()) {
                            std::string extension = ".jpg";
                            
                            // Try to determine extension from content type
                            for (const auto& header : headers) {
                                if (header.first == "Content-Type") {
                                    if (header.second.value.empty()) {
                                        std::cout << "DEBUG: Content-Type value is empty!" << std::endl;
                                        continue;
                                    }
                                    std::string ct = header.second.value;
                                    if (ct.find("png") != std::string::npos) {
                                        extension = ".png";
                                    } else if (ct.find("gif") != std::string::npos) {
                                        extension = ".gif";
                                    } else if (ct.find("jpeg") != std::string::npos || 
                                               ct.find("jpg") != std::string::npos) {
                                        extension = ".jpg";
                                    }
                                }
                            }
                            
                            std::string filename = generate_random_filename(extension);
                            std::string filepath = "uploads/" + filename;
                            
                            // Create uploads directory if it doesn't exist
                            fs::create_directories("uploads");
                            
                            // Save file
                            std::cout << "DEBUG: Saving image to: " << filepath << std::endl;
                            std::ofstream ofs(filepath, std::ios::binary);
                            if (ofs) {
                                ofs.write(part.body.data(), part.body.size());
                                ofs.close();
                                image_path = filename;
                                std::cout << "DEBUG: Image saved successfully as: " << filename << std::endl;
                            } else {
                                std::cout << "DEBUG: Failed to open file for writing: " << filepath << std::endl;
                            }
                        }
                    } else {
                        std::cout << "DEBUG: Unknown part_name: '" << part_name << "', body size: " << part.body.size() << std::endl;
                    }
                }
            } else {
                // If not multipart, try to parse as JSON (fallback for compatibility)
                if (!req.body.empty()) {
                    try {
                        auto body = json::parse(req.body);
                        user_id = body.value("user_id", 0);
                        content_text = body.value("content_text", "");
                        image_path = body.value("image_path", "");
                    } catch (const std::exception& e) {
                        std::cout << "DEBUG: Failed to parse JSON body: " << e.what() << std::endl;
                    }
                }
            }

            // If still not set, try to get from query parameters
            if (user_id <= 0) {
                auto user_id_param = req.url_params.get("user_id");
                if (user_id_param) {
                    try {
                        user_id = std::stoi(std::string(user_id_param));
                        std::cout << "DEBUG: Got user_id from query params: " << user_id << std::endl;
                    } catch (...) {
                        std::cout << "DEBUG: Failed to parse user_id from query params" << std::endl;
                    }
                }
            }
            
            if (content_text.empty()) {
                auto content_param = req.url_params.get("content_text");
                if (content_param) {
                    content_text = std::string(content_param);
                    std::cout << "DEBUG: Got content_text from query params: " << content_text << std::endl;
                }
            }

            std::cout << "DEBUG: Received post data - user_id=" << user_id << ", content_text='" << content_text << "', image_path='" << image_path << "'" << std::endl;

            if (user_id <= 0 || content_text.empty()) {
                std::string error_msg = "";
                if (user_id <= 0) error_msg += "user_id is invalid/missing; ";
                if (content_text.empty()) error_msg += "content_text is empty; ";
                
                json response = {
                    {"status", "error"},
                    {"message", "Missing required fields: " + error_msg}
                };
                auto res = crow::response(400, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            }

            int post_id = db.create_post(user_id, content_text, image_path);

            if (post_id > 0) {
                json response = {
                    {"status", "success"},
                    {"post_id", post_id},
                    {"image_path", image_path}
                };
                auto res = crow::response(200, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            } else {
                json response = {
                    {"status", "error"},
                    {"message", "Failed to create post"}
                };
                auto res = crow::response(500, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            }
        } catch (const std::exception& e) {
            json response = {
                {"status", "error"},
                {"message", std::string("Error: ") + e.what()}
            };
            auto res = crow::response(400, response.dump());
            res.add_header("Content-Type", "application/json");
            add_cors_headers(res);
            return res;
        }
    });

    // GET /api/posts - Отримати всі пости
    CROW_ROUTE(app, "/api/posts").methods("GET"_method)
    ([&db]() {
        try {
            auto posts = db.get_all_posts();
            json response = json::array();

            for (const auto& post : posts) {
                json post_json = {
                    {"id", post.id},
                    {"user_id", post.user_id},
                    {"username", post.username},
                    {"content_text", post.content_text},
                    {"image_path", post.image_path},
                    {"created_at", post.created_at}
                };
                response.push_back(post_json);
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

    // GET /api/posts/<id> - Отримати конкретний пост
    CROW_ROUTE(app, "/api/posts/<int>").methods("GET"_method)
    ([&db](int post_id) {
        try {
            Post* post = db.get_post_by_id(post_id);

            if (post) {
                json response = {
                    {"id", post->id},
                    {"user_id", post->user_id},
                    {"username", post->username},
                    {"content_text", post->content_text},
                    {"image_path", post->image_path},
                    {"created_at", post->created_at}
                };
                delete post;
                auto res = crow::response(200, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            } else {
                json response = {
                    {"status", "error"},
                    {"message", "Post not found"}
                };
                auto res = crow::response(404, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            }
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

    // DELETE /api/posts/<id> - Видалити пост
    CROW_ROUTE(app, "/api/posts/<int>").methods("DELETE"_method)
    ([&db](int post_id) {
        try {
            bool success = db.delete_post(post_id);

            if (success) {
                json response = {
                    {"status", "success"},
                    {"message", "Post deleted"}
                };
                auto res = crow::response(200, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            } else {
                json response = {
                    {"status", "error"},
                    {"message", "Failed to delete post"}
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
            auto res = crow::response(500, response.dump());
            res.add_header("Content-Type", "application/json");
            add_cors_headers(res);
            return res;
        }
    });

    // POST /api/posts/<id>/comments - Додати коментар до поста
    CROW_ROUTE(app, "/api/posts/<int>/comments").methods("POST"_method)
    ([&db](const crow::request& req, int post_id) {
        try {
            auto body = json::parse(req.body);
            int user_id = body.value("user_id", 0);
            std::string comment_text = body.value("comment_text", "");

            if (user_id <= 0 || comment_text.empty()) {
                json response = {
                    {"status", "error"},
                    {"message", "Missing required fields"}
                };
                auto res = crow::response(400, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            }

            int comment_id = db.create_comment(post_id, user_id, comment_text);

            if (comment_id > 0) {
                json response = {
                    {"status", "success"},
                    {"comment_id", comment_id}
                };
                auto res = crow::response(200, response.dump());
                res.add_header("Content-Type", "application/json");
                add_cors_headers(res);
                return res;
            } else {
                json response = {
                    {"status", "error"},
                    {"message", "Failed to create comment"}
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

    // GET /api/posts/<id>/comments - Отримати коментарі до поста
    CROW_ROUTE(app, "/api/posts/<int>/comments").methods("GET"_method)
    ([&db](int post_id) {
        try {
            auto comments = db.get_comments_by_post(post_id);
            json response = json::array();

            for (const auto& comment : comments) {
                json comment_json = {
                    {"id", comment.id},
                    {"post_id", comment.post_id},
                    {"user_id", comment.user_id},
                    {"username", comment.username},
                    {"comment_text", comment.comment_text},
                    {"created_at", comment.created_at}
                };
                response.push_back(comment_json);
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

    // Маршрути OPTIONS для CORS preflight запитів
    CROW_ROUTE(app, "/api/posts").methods("OPTIONS"_method)
    ([]() {
        auto res = crow::response(204);
        add_cors_headers(res);
        return res;
    });

    CROW_ROUTE(app, "/api/posts/<int>").methods("OPTIONS"_method)
    ([](int) {
        auto res = crow::response(204);
        add_cors_headers(res);
        return res;
    });

    CROW_ROUTE(app, "/api/posts/<int>/comments").methods("OPTIONS"_method)
    ([](int) {
        auto res = crow::response(204);
        add_cors_headers(res);
        return res;
    });
}
