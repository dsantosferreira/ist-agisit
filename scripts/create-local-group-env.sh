#!/usr/bin/env bash

source .env

SECRET_KEY="$1"

if [ -z "$SECRET_KEY" ]; then
  echo "Usage: $0 <SECRET_KEY>"
  exit 1
fi

rm -f microservices/group_service/.env

touch microservices/group_service/.env

echo "PSQL_USER = $GROUP_POSTGRES_USERNAME" >> microservices/group_service/.env
echo "PSQL_PASSWORD = $GROUP_POSTGRES_PASSWORD" >> microservices/group_service/.env
echo -e "DB_ADDR = group-db-service\nDB_NAME = group_db\nDB_PORT = 5432\nAUTH_ADDR = auth-service\nAUTH_PORT = 5000\nMESSAGE_ADDR = message-service\nMESSAGE_PORT = 5000\nFLASK_SECRET_KEY = $SECRET_KEY\n" >> microservices/group_service/.env
