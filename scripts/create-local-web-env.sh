#!/usr/bin/env bash

source .env

rm -f web/.env

touch web/.env

echo -e "AUTH_ADDR = auth-service\nAUTH_PORT = 5000\nGROUP_ADDR = group-service\nGROUP_PORT = 5000\nMESSAGE_ADDR = message-service\nMESSAGE_PORT = 5000\n" >> web/.env
