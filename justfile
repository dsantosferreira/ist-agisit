set shell := ["bash", "-uc"]

default:
  @just --list

# Nodes definition
nodes := "balancer1 web1 auth group message auth_db group_db message_db"

microservices := "auth group message"
docker_targets := "web auth group message"

inventory:
  #!/usr/bin/env bash
  rm -f ansible/inventory.ini
  for node in {{nodes}}; do
    ip=$(docker inspect --format '{{{{ .NetworkSettings.Networks.agisit25_g7_network.IPAddress }}' $node)
    echo "$node ansible_host=$ip ansible_user=root ansible_connection=ssh" >> ansible/inventory.ini
  done

  echo "[balancer]" >> ansible/inventory.ini
  echo "balancer1" >> ansible/inventory.ini

  echo "[web]" >> ansible/inventory.ini
  echo "web1" >> ansible/inventory.ini

  echo "[backend]" >> ansible/inventory.ini
  for node in "auth" "group" "message"; do
      echo "$node" >> ansible/inventory.ini
  done

  echo "[db]" >> ansible/inventory.ini
  for node in "auth_db" "group_db" "message_db"; do
      echo "$node" >> ansible/inventory.ini
  done

gen-ssh-keys:
  #!/usr/bin/env bash
  if [ ! -d gcpcloud/ssh-keys ]; then
    mkdir gcpcloud/ssh-keys
    ssh-keygen -N "" -f gcpcloud/ssh-keys/id_rsa -t rsa -b 2048
  fi

start-local-docker: gen-ssh-keys && inventory
  docker compose build
  docker compose up -d

deploy-local:
  #!/usr/bin/env bash
  docker exec -it mgmt bash -c 'cd agisit25-g7/ansible && ansible-playbook deploy.yaml'
  echo "Load balancer reachable at http://localhost:8080"

stop-local:
  docker compose down

start-gcp:
  docker build -f docker-images/mgmt/Dockerfile -t mgmt .
  docker run --rm --name mgmt --hostname mgmt -v "$(pwd):/root/agisit-g7" -d mgmt

stop-gcp:
  docker stop mgmt

mgmt:
  docker exec -it mgmt bash

ps:
  docker ps

clean:
  rm -rf ansible/inventory.ini ssh-keys

create-docker-images:
  #!/usr/bin/env bash
  docker build -f docker-images/common/Dockerfile --build-arg COPY_FOLDER=web -t web .
  for microservice in {{microservices}}; do
    docker build -f docker-images/common/Dockerfile --build-arg COPY_FOLDER=microservices/${microservice}_service -t $microservice .
  done

  for docker_target in {{docker_targets}}; do
    docker tag ${docker_target} dsantosferreira/${docker_target}:latest
    docker push dsantosferreira/${docker_target}:latest
  done
