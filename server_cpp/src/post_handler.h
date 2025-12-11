#ifndef POST_HANDLER_H
#define POST_HANDLER_H

#include <crow.h>
#include "database.h"

void setup_post_routes(crow::SimpleApp& app, Database& db);

#endif
