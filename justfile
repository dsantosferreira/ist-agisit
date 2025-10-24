set shell := ["bash", "-c"]

default:
  @just --list

# Nodes definition
nodes := "balancer1 web1 auth group message auth_db group_db message_db"

microservices := "auth group message"
docker_targets := "web auth group message"

setup-local-env:
  #!/usr/bin/env bash
  rm -f .env
  cp .env_template .env
  source .env

  SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(24))")

  echo "$SECRET_KEY"

  scripts/create-local-web-env.sh "$SECRET_KEY"
  scripts/create-local-auth-env.sh "$SECRET_KEY"
  scripts/create-local-group-env.sh "$SECRET_KEY"
  scripts/create-local-message-env.sh "$SECRET_KEY"

start-local-docker: setup-local-env
  docker compose build
  docker compose up -d

stop-local:
  docker compose down

start-gcp:
  docker build -f docker-images/mgmt/Dockerfile -t mgmt .
  docker run --rm --name mgmt --hostname mgmt -v "$(pwd):/root/agisit-g7" -d mgmt

run-gcp:
  docker build -f docker-images/mgmt/Dockerfile -t mgmt .
  docker run --rm --name mgmt --hostname mgmt -v "$(pwd):/root/agisit-g7" -d mgmt
  docker exec -it mgmt bash -c 'cd agisit-g7/gcpcloud && ./deploy.sh'

stop-gcp:
  docker stop mgmt

teardown-gcp:
  docker exec -it mgmt bash -c 'cd agisit-g7/gcpcloud && ./teardown.sh'

mgmt:
  docker exec -it mgmt bash

ps:
  docker ps

clean:
  rm -rf ansible/inventory.ini ssh-keys

create-docker-images:
  #!/usr/bin/env bash
  rm -f .env
  cp .env_template .env
  source .env

  SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(24))")

  scripts/create-web-env.sh "$SECRET_KEY"
  scripts/create-auth-env.sh "$SECRET_KEY"
  scripts/create-group-env.sh "$SECRET_KEY"
  scripts/create-message-env.sh "$SECRET_KEY"

  docker login
  username="$DOCKER_USERNAME"
  echo "$username" > gcpcloud/docker_username;
  docker build -f docker-images/common/Dockerfile --build-arg COPY_FOLDER=web -t web .
  for microservice in {{microservices}}; do
    docker build -f docker-images/common/Dockerfile --build-arg COPY_FOLDER=microservices/${microservice}_service -t $microservice .
  done

  for docker_target in {{docker_targets}}; do
    docker tag ${docker_target} ${username}/${docker_target}:latest
    docker push ${username}/${docker_target}:latest
  done

deploy: create-docker-images && run-gcp

destroy: teardown-gcp && stop-gcp