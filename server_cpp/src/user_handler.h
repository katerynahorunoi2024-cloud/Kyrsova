#ifndef USER_HANDLER_H
#define USER_HANDLER_H

#include <crow.h>
#include "database.h"

void setup_user_routes(crow::SimpleApp& app, Database& db);

#endif
