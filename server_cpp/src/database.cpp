#include "database.h"
#include <iostream>
#include <chrono>
#include <iomanip>
#include <sstream>

Database::Database(const std::string& path) : db(nullptr), db_path(path) {}

Database::~Database() {
    if (db) {
        sqlite3_close(db);
    }
}

bool Database::initialize() {
    int rc = sqlite3_open(db_path.c_str(), &db);
    if (rc != SQLITE_OK) {
        std::cerr << "Не можна відкрити БД: " << sqlite3_errmsg(db) << std::endl;
        return false;
    }

    const char* sql_users = R"(
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        );
    )";

    const char* sql_posts = R"(
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            content_text TEXT NOT NULL,
            image_path TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
    )";

    const char* sql_comments = R"(
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            comment_text TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (post_id) REFERENCES posts(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
    )";

    char* err_msg = nullptr;
    
    rc = sqlite3_exec(db, sql_users, nullptr, nullptr, &err_msg);
    if (rc != SQLITE_OK) {
        std::cerr << "Помилка SQL: " << err_msg << std::endl;
        sqlite3_free(err_msg);
        return false;
    }

    rc = sqlite3_exec(db, sql_posts, nullptr, nullptr, &err_msg);
    if (rc != SQLITE_OK) {
        std::cerr << "Помилка SQL: " << err_msg << std::endl;
        sqlite3_free(err_msg);
        return false;
    }

    rc = sqlite3_exec(db, sql_comments, nullptr, nullptr, &err_msg);
    if (rc != SQLITE_OK) {
        std::cerr << "Помилка SQL: " << err_msg << std::endl;
        sqlite3_free(err_msg);
        return false;
    }

    const char* sql_likes = R"(
        CREATE TABLE IF NOT EXISTS likes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (post_id) REFERENCES posts(id),
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(post_id, user_id)
        );
    )";

    rc = sqlite3_exec(db, sql_likes, nullptr, nullptr, &err_msg);
    if (rc != SQLITE_OK) {
        std::cerr << "Помилка SQL: " << err_msg << std::endl;
        sqlite3_free(err_msg);
        return false;
    }

    const char* sql_messages = R"(
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            message_text TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (sender_id) REFERENCES users(id),
            FOREIGN KEY (receiver_id) REFERENCES users(id)
        );
    )";

    rc = sqlite3_exec(db, sql_messages, nullptr, nullptr, &err_msg);
    if (rc != SQLITE_OK) {
        std::cerr << "Помилка SQL: " << err_msg << std::endl;
        sqlite3_free(err_msg);
        return false;
    }

    return true;
}

int Database::create_user(const std::string& username, const std::string& password_hash) {
    const char* sql = "INSERT INTO users (username, password_hash) VALUES (?, ?);";
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return -1;
    }

    sqlite3_bind_text(stmt, 1, username.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(stmt, 2, password_hash.c_str(), -1, SQLITE_TRANSIENT);

    if (sqlite3_step(stmt) != SQLITE_DONE) {
        sqlite3_finalize(stmt);
        return -1;
    }

    int user_id = sqlite3_last_insert_rowid(db);
    sqlite3_finalize(stmt);
    return user_id;
}

User* Database::get_user_by_username(const std::string& username) {
    const char* sql = "SELECT id, username, password_hash FROM users WHERE username = ?;";
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return nullptr;
    }

    sqlite3_bind_text(stmt, 1, username.c_str(), -1, SQLITE_TRANSIENT);

    if (sqlite3_step(stmt) == SQLITE_ROW) {
        User* user = new User();
        user->id = sqlite3_column_int(stmt, 0);
        user->username = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 1));
        user->password_hash = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 2));
        sqlite3_finalize(stmt);
        return user;
    }

    sqlite3_finalize(stmt);
    return nullptr;
}

User* Database::get_user_by_id(int id) {
    const char* sql = "SELECT id, username, password_hash FROM users WHERE id = ?;";
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return nullptr;
    }

    sqlite3_bind_int(stmt, 1, id);

    if (sqlite3_step(stmt) == SQLITE_ROW) {
        User* user = new User();
        user->id = sqlite3_column_int(stmt, 0);
        user->username = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 1));
        user->password_hash = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 2));
        sqlite3_finalize(stmt);
        return user;
    }

    sqlite3_finalize(stmt);
    return nullptr;
}

int Database::create_post(int user_id, const std::string& content_text, const std::string& image_path) {
    auto now = std::chrono::system_clock::now();
    auto time_t_now = std::chrono::system_clock::to_time_t(now);
    std::stringstream ss;
    ss << std::put_time(std::gmtime(&time_t_now), "%Y-%m-%dT%H:%M:%SZ");
    std::string created_at = ss.str();

    const char* sql = "INSERT INTO posts (user_id, content_text, image_path, created_at) VALUES (?, ?, ?, ?);";
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return -1;
    }

    sqlite3_bind_int(stmt, 1, user_id);
    sqlite3_bind_text(stmt, 2, content_text.c_str(), -1, SQLITE_TRANSIENT);
    
    if (image_path.empty()) {
        sqlite3_bind_null(stmt, 3);
    } else {
        sqlite3_bind_text(stmt, 3, image_path.c_str(), -1, SQLITE_TRANSIENT);
    }
    
    sqlite3_bind_text(stmt, 4, created_at.c_str(), -1, SQLITE_TRANSIENT);

    if (sqlite3_step(stmt) != SQLITE_DONE) {
        sqlite3_finalize(stmt);
        return -1;
    }

    int post_id = sqlite3_last_insert_rowid(db);
    sqlite3_finalize(stmt);
    return post_id;
}

std::vector<Post> Database::get_all_posts() {
    std::vector<Post> posts;
    const char* sql = R"(
        SELECT p.id, p.user_id, u.username, p.content_text, p.image_path, p.created_at
        FROM posts p
        JOIN users u ON p.user_id = u.id
        ORDER BY p.created_at DESC;
    )";
    
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return posts;
    }

    while (sqlite3_step(stmt) == SQLITE_ROW) {
        Post post;
        post.id = sqlite3_column_int(stmt, 0);
        post.user_id = sqlite3_column_int(stmt, 1);
        post.username = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 2));
        post.content_text = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 3));
        
        const unsigned char* img_path = sqlite3_column_text(stmt, 4);
        post.image_path = img_path ? reinterpret_cast<const char*>(img_path) : "";
        
        post.created_at = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 5));
        posts.push_back(post);
    }

    sqlite3_finalize(stmt);
    return posts;
}

Post* Database::get_post_by_id(int post_id) {
    const char* sql = R"(
        SELECT p.id, p.user_id, u.username, p.content_text, p.image_path, p.created_at
        FROM posts p
        JOIN users u ON p.user_id = u.id
        WHERE p.id = ?;
    )";
    
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return nullptr;
    }

    sqlite3_bind_int(stmt, 1, post_id);

    if (sqlite3_step(stmt) == SQLITE_ROW) {
        Post* post = new Post();
        post->id = sqlite3_column_int(stmt, 0);
        post->user_id = sqlite3_column_int(stmt, 1);
        post->username = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 2));
        post->content_text = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 3));
        
        const unsigned char* img_path = sqlite3_column_text(stmt, 4);
        post->image_path = img_path ? reinterpret_cast<const char*>(img_path) : "";
        
        post->created_at = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 5));
        sqlite3_finalize(stmt);
        return post;
    }

    sqlite3_finalize(stmt);
    return nullptr;
}

bool Database::delete_post(int post_id) {
    const char* sql = "DELETE FROM posts WHERE id = ?;";
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return false;
    }

    sqlite3_bind_int(stmt, 1, post_id);

    bool success = sqlite3_step(stmt) == SQLITE_DONE;
    sqlite3_finalize(stmt);
    return success;
}

int Database::create_comment(int post_id, int user_id, const std::string& comment_text) {
    auto now = std::chrono::system_clock::now();
    auto time_t_now = std::chrono::system_clock::to_time_t(now);
    std::stringstream ss;
    ss << std::put_time(std::gmtime(&time_t_now), "%Y-%m-%dT%H:%M:%SZ");
    std::string created_at = ss.str();

    const char* sql = "INSERT INTO comments (post_id, user_id, comment_text, created_at) VALUES (?, ?, ?, ?);";
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return -1;
    }

    sqlite3_bind_int(stmt, 1, post_id);
    sqlite3_bind_int(stmt, 2, user_id);
    sqlite3_bind_text(stmt, 3, comment_text.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(stmt, 4, created_at.c_str(), -1, SQLITE_TRANSIENT);

    if (sqlite3_step(stmt) != SQLITE_DONE) {
        sqlite3_finalize(stmt);
        return -1;
    }

    int comment_id = sqlite3_last_insert_rowid(db);
    sqlite3_finalize(stmt);
    return comment_id;
}

std::vector<Comment> Database::get_comments_by_post(int post_id) {
    std::vector<Comment> comments;
    const char* sql = R"(
        SELECT c.id, c.post_id, c.user_id, u.username, c.comment_text, c.created_at
        FROM comments c
        JOIN users u ON c.user_id = u.id
        WHERE c.post_id = ?
        ORDER BY c.created_at ASC;
    )";
    
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return comments;
    }

    sqlite3_bind_int(stmt, 1, post_id);

    while (sqlite3_step(stmt) == SQLITE_ROW) {
        Comment comment;
        comment.id = sqlite3_column_int(stmt, 0);
        comment.post_id = sqlite3_column_int(stmt, 1);
        comment.user_id = sqlite3_column_int(stmt, 2);
        comment.username = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 3));
        comment.comment_text = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 4));
        comment.created_at = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 5));
        comments.push_back(comment);
    }

    sqlite3_finalize(stmt);
    return comments;
}

std::vector<User> Database::get_all_users() {
    std::vector<User> users;
    const char* sql = "SELECT id, username FROM users ORDER BY username ASC;";
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return users;
    }

    while (sqlite3_step(stmt) == SQLITE_ROW) {
        User user;
        user.id = sqlite3_column_int(stmt, 0);
        user.username = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 1));
        user.password_hash = "";
        users.push_back(user);
    }

    sqlite3_finalize(stmt);
    return users;
}

bool Database::like_post(int post_id, int user_id) {
    // Check if already liked - don't add duplicate
    if (has_user_liked(post_id, user_id)) {
        return false;
    }

    auto now = std::chrono::system_clock::now();
    auto time_t_now = std::chrono::system_clock::to_time_t(now);
    std::stringstream ss;
    ss << std::put_time(std::gmtime(&time_t_now), "%Y-%m-%dT%H:%M:%SZ");
    std::string created_at = ss.str();

    const char* sql = "INSERT INTO likes (post_id, user_id, created_at) VALUES (?, ?, ?);";
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return false;
    }

    sqlite3_bind_int(stmt, 1, post_id);
    sqlite3_bind_int(stmt, 2, user_id);
    sqlite3_bind_text(stmt, 3, created_at.c_str(), -1, SQLITE_TRANSIENT);

    bool success = sqlite3_step(stmt) == SQLITE_DONE;
    sqlite3_finalize(stmt);
    return success;
}

bool Database::unlike_post(int post_id, int user_id) {
    const char* sql = "DELETE FROM likes WHERE post_id = ? AND user_id = ?;";
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return false;
    }

    sqlite3_bind_int(stmt, 1, post_id);
    sqlite3_bind_int(stmt, 2, user_id);

    bool success = sqlite3_step(stmt) == SQLITE_DONE;
    sqlite3_finalize(stmt);
    return success;
}

int Database::get_likes_count(int post_id) {
    const char* sql = "SELECT COUNT(*) FROM likes WHERE post_id = ?;";
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return 0;
    }

    sqlite3_bind_int(stmt, 1, post_id);

    int count = 0;
    if (sqlite3_step(stmt) == SQLITE_ROW) {
        count = sqlite3_column_int(stmt, 0);
    }

    sqlite3_finalize(stmt);
    return count;
}

bool Database::has_user_liked(int post_id, int user_id) {
    const char* sql = "SELECT COUNT(*) FROM likes WHERE post_id = ? AND user_id = ?;";
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return false;
    }

    sqlite3_bind_int(stmt, 1, post_id);
    sqlite3_bind_int(stmt, 2, user_id);

    bool liked = false;
    if (sqlite3_step(stmt) == SQLITE_ROW) {
        liked = sqlite3_column_int(stmt, 0) > 0;
    }

    sqlite3_finalize(stmt);
    return liked;
}

std::vector<int> Database::get_post_likes(int post_id) {
    std::vector<int> user_ids;
    const char* sql = "SELECT user_id FROM likes WHERE post_id = ?;";
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return user_ids;
    }

    sqlite3_bind_int(stmt, 1, post_id);

    while (sqlite3_step(stmt) == SQLITE_ROW) {
        int user_id = sqlite3_column_int(stmt, 0);
        user_ids.push_back(user_id);
    }

    sqlite3_finalize(stmt);
    return user_ids;
}

int Database::create_message(int sender_id, int receiver_id, const std::string& message_text) {
    auto now = std::chrono::system_clock::now();
    auto time_t_now = std::chrono::system_clock::to_time_t(now);
    std::stringstream ss;
    ss << std::put_time(std::gmtime(&time_t_now), "%Y-%m-%dT%H:%M:%SZ");
    std::string created_at = ss.str();

    const char* sql = "INSERT INTO messages (sender_id, receiver_id, message_text, created_at) VALUES (?, ?, ?, ?);";
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return -1;
    }

    sqlite3_bind_int(stmt, 1, sender_id);
    sqlite3_bind_int(stmt, 2, receiver_id);
    sqlite3_bind_text(stmt, 3, message_text.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(stmt, 4, created_at.c_str(), -1, SQLITE_TRANSIENT);

    if (sqlite3_step(stmt) != SQLITE_DONE) {
        sqlite3_finalize(stmt);
        return -1;
    }

    int message_id = sqlite3_last_insert_rowid(db);
    sqlite3_finalize(stmt);
    return message_id;
}

std::vector<Message> Database::get_messages(int user_id1, int user_id2) {
    std::vector<Message> messages;
    const char* sql = R"(
        SELECT m.id, m.sender_id, m.receiver_id, m.message_text, m.created_at, u.username
        FROM messages m
        JOIN users u ON m.sender_id = u.id
        WHERE (m.sender_id = ? AND m.receiver_id = ?) OR (m.sender_id = ? AND m.receiver_id = ?)
        ORDER BY m.created_at ASC;
    )";
    
    sqlite3_stmt* stmt;

    if (sqlite3_prepare_v2(db, sql, -1, &stmt, nullptr) != SQLITE_OK) {
        return messages;
    }

    sqlite3_bind_int(stmt, 1, user_id1);
    sqlite3_bind_int(stmt, 2, user_id2);
    sqlite3_bind_int(stmt, 3, user_id2);
    sqlite3_bind_int(stmt, 4, user_id1);

    while (sqlite3_step(stmt) == SQLITE_ROW) {
        Message msg;
        msg.id = sqlite3_column_int(stmt, 0);
        msg.sender_id = sqlite3_column_int(stmt, 1);
        msg.receiver_id = sqlite3_column_int(stmt, 2);
        msg.message_text = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 3));
        msg.created_at = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 4));
        msg.sender_username = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 5));
        messages.push_back(msg);
    }

    sqlite3_finalize(stmt);
    return messages;
}
