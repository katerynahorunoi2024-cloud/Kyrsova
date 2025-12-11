#ifndef UTILS_H
#define UTILS_H

#include <string>

std::string hash_password(const std::string& password);
bool verify_password(const std::string& password, const std::string& hash);

#endif
