#!/usr/bin/env bash

source .env

rm -f microservices/auth_service/.env

touch microservices/auth_service/.env

echo "PSQL_USER = $AUTH_POSTGRES_USERNAME" >> microservices/auth_service/.env
echo "PSQL_PASSWORD = $AUTH_POSTGRES_PASSWORD" >> microservices/auth_service/.env
echo -e "DB_ADDR = auth-db-service\nDB_NAME = auth_db\nDB_PORT = 5432\nGROUP_ADDR = group-service\nGROUP_PORT = 5000\nMESSAGE_ADDR = message-service\nMESSAGE_PORT = 5000\n" >> microservices/auth_service/.env
