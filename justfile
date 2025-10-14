set shell := ["bash", "-uc"]

default:
  @just --list

# Nodes definition
nodes := "balancer1 web1 auth group message auth_db group_db message_db"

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
  if [ ! -d ssh-keys ]; then
    mkdir ssh-keys
    ssh-keygen -N "" -f ssh-keys/id_rsa -t rsa -b 2048
  fi

start: gen-ssh-keys && inventory
  docker compose build
  docker compose up -d

deploy:
  #!/usr/bin/env bash
  docker exec -it mgmt bash -c 'cd agisit25-g7/ansible && ansible-playbook deploy.yaml'
  echo "Load balancer reachable at http://localhost:8080"
  
mgmt:
  docker exec -it mgmt bash

ps:
  docker ps

stop:
  docker compose down

clean:
  rm -rf ansible/inventory.ini ssh-keys
