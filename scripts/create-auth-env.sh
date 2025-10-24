#!/usr/bin/env bash

source .env

SECRET_KEY="$1"

if [ -z "$SECRET_KEY" ]; then
  echo "Usage: $0 <SECRET_KEY>"
  exit 1
fi

rm -f microservices/auth_service/.env

touch microservices/auth_service/.env

echo "PSQL_USER = $AUTH_POSTGRES_USERNAME" >> microservices/auth_service/.env
echo "PSQL_PASSWORD = $AUTH_POSTGRES_PASSWORD" >> microservices/auth_service/.env
echo -e "DB_ADDR = auth-db-service\nDB_NAME = auth_db\nDB_PORT = 5432\nGROUP_ADDR = group-service\nGROUP_PORT = 5000\nMESSAGE_ADDR = message-service\nMESSAGE_PORT = 5000\nFLASK_SECRET_KEY = $SECRET_KEY\n" >> microservices/auth_service/.env
