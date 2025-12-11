#ifndef MESSAGING_HANDLER_H
#define MESSAGING_HANDLER_H

#include <crow.h>
#include "database.h"

void setup_messaging_routes(crow::SimpleApp& app, Database& db);
void setup_like_routes(crow::SimpleApp& app, Database& db);

#endif
