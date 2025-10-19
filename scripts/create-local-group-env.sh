#!/usr/bin/env bash

source .env

rm -f microservices/group_service/.env

touch microservices/group_service/.env

echo "PSQL_USER = $GROUP_POSTGRES_USERNAME" >> microservices/group_service/.env
echo "PSQL_PASSWORD = $GROUP_POSTGRES_PASSWORD" >> microservices/group_service/.env
echo -e "DB_ADDR = group-db-service\nDB_NAME = group_db\nDB_PORT = 5432\nAUTH_ADDR = auth-service\nAUTH_PORT = 5001\nMESSAGE_ADDR = message-service\nMESSAGE_PORT = 5003\n" >> microservices/group_service/.env
