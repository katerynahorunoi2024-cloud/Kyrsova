// Спрощена реалізація хешування для демонстрації
// У продакшені використовуйте bcrypt або Argon2
#include "utils.h"
#include <random>
#include <sstream>
#include <iomanip>

// Простий хеш для демонстрації (у продакшені використовуйте bcrypt або Argon2)
std::string simple_hash(const std::string& input, const std::string& salt) {
    std::hash<std::string> hasher;
    size_t hash = hasher(input + salt);
    std::stringstream ss;
    ss << std::hex << std::setw(16) << std::setfill('0') << hash;
    return ss.str();
}

std::string generate_salt() {
    std::random_device rd;
    std::mt19937 gen(rd());
    std::uniform_int_distribution<> dis(0, 255);
    
    std::stringstream ss;
    for (int i = 0; i < 16; ++i) {
        ss << std::hex << std::setw(2) << std::setfill('0') << dis(gen);
    }
    return ss.str();
}

std::string hash_password(const std::string& password) {
    std::string salt = generate_salt();
    std::string hash = simple_hash(password, salt);
    return salt + ":" + hash;
}

bool verify_password(const std::string& password, const std::string& hash) {
    size_t pos = hash.find(':');
    if (pos == std::string::npos) return false;
    
    std::string salt = hash.substr(0, pos);
    std::string stored_hash = hash.substr(pos + 1);
    std::string computed_hash = simple_hash(password, salt);
    
    return computed_hash == stored_hash;
}