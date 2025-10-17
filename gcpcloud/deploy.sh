#!/usr/bin/env bash

ssh-keygen -t rsa -b 2048;

terraform init;
terraform plan;
terraform apply -auto-approve;

bash ./generate_gcp_hosts.sh;