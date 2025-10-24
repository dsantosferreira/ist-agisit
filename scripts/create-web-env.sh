#!/usr/bin/env bash

source .env

SECRET_KEY="$1"

if [ -z "$SECRET_KEY" ]; then
  echo "Usage: $0 <SECRET_KEY>"
  exit 1
fi

rm -f web/.env

touch web/.env


echo -e "AUTH_ADDR = auth-service\nAUTH_PORT = 5000\nGROUP_ADDR = group-service\nGROUP_PORT = 5000\nMESSAGE_ADDR = message-service\nMESSAGE_PORT = 5000\nFLASK_SECRET_KEY = $SECRET_KEY\n" >> web/.env
