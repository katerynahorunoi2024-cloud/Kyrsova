#ifndef DATABASE_H
#define DATABASE_H

#include <string>
#include <vector>
#include <sqlite3.h>
#include <nlohmann/json.hpp>

using json = nlohmann::json;

struct User {
    int id;
    std::string username;
    std::string password_hash;
};

struct Post {
    int id;
    int user_id;
    std::string username;
    std::string content_text;
    std::string image_path;
    std::string created_at;
};

struct Comment {
    int id;
    int post_id;
    int user_id;
    std::string username;
    std::string comment_text;
    std::string created_at;
};

struct Like {
    int id;
    int post_id;
    int user_id;
    std::string created_at;
};

struct Message {
    int id;
    int sender_id;
    int receiver_id;
    std::string message_text;
    std::string created_at;
    std::string sender_username;
};

class Database {
private:
    sqlite3* db;
    std::string db_path;

public:
    Database(const std::string& path);
    ~Database();
    
    bool initialize();
    
    int create_user(const std::string& username, const std::string& password_hash);
    User* get_user_by_username(const std::string& username);
    User* get_user_by_id(int id);
    std::vector<User> get_all_users();
    
    int create_post(int user_id, const std::string& content_text, const std::string& image_path);
    std::vector<Post> get_all_posts();
    Post* get_post_by_id(int post_id);
    bool delete_post(int post_id);
    
    int create_comment(int post_id, int user_id, const std::string& comment_text);
    std::vector<Comment> get_comments_by_post(int post_id);
    
    bool like_post(int post_id, int user_id);
    bool unlike_post(int post_id, int user_id);
    int get_likes_count(int post_id);
    bool has_user_liked(int post_id, int user_id);
    std::vector<int> get_post_likes(int post_id);
    
    int create_message(int sender_id, int receiver_id, const std::string& message_text);
    std::vector<Message> get_messages(int user_id1, int user_id2);
};

#endif
