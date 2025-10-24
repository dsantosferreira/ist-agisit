#!/usr/bin/env bash

source .env

SECRET_KEY="$1"

if [ -z "$SECRET_KEY" ]; then
  echo "Usage: $0 <SECRET_KEY>"
  exit 1
fi

rm -f microservices/message_service/.env

touch microservices/message_service/.env

echo "PSQL_USER = $MESSAGE_POSTGRES_USERNAME" >> microservices/message_service/.env
echo "PSQL_PASSWORD = $MESSAGE_POSTGRES_PASSWORD" >> microservices/message_service/.env
echo -e "DB_ADDR = message-db-service\nDB_NAME = message_db\nDB_PORT = 5432\nGROUP_ADDR = group-service\nGROUP_PORT = 5000\nAUTH_ADDR = auth-service\nAUTH_PORT = 5000\nFLASK_SECRET_KEY = $SECRET_KEY\n" >> microservices/message_service/.env
