#!/usr/bin/env bash

# Create ssh keys for ansible communication
ssh-keygen -t rsa -b 2048;

# Provision infrastructure. Do not forget to change the necessary variables
terraform init;
terraform plan;
terraform apply -auto-approve;

# Generate the gcphosts file necessary for the ansible plays
./scripts/generate_gcp_hosts.sh;

export DOCKER_USERNAME=$(cat docker_username)
source ../.env

ansible-playbook ansible-gcp-configure-nodes.yml
ansible-playbook ansible-k8s-install.yml
ansible-playbook ansible-prepare-disks.yml
ansible-playbook ansible-create-cluster.yml
ansible-playbook ansible-workers-join.yml

envsubst < deployment-template.yaml > deployment.yaml

ansible-playbook ansible-start-deployment.yml \
  -e "AUTH_POSTGRES_USERNAME=$AUTH_POSTGRES_USERNAME" \
  -e "AUTH_POSTGRES_PASSWORD=$AUTH_POSTGRES_PASSWORD" \
  -e "GROUP_POSTGRES_USERNAME=$GROUP_POSTGRES_USERNAME" \
  -e "GROUP_POSTGRES_PASSWORD=$GROUP_POSTGRES_PASSWORD" \
  -e "MESSAGE_POSTGRES_USERNAME=$MESSAGE_POSTGRES_USERNAME" \
  -e "MESSAGE_POSTGRES_PASSWORD=$MESSAGE_POSTGRES_PASSWORD" \
  -e "GRAFANA_PASSWORD=$GRAFANA_PASSWORD"
