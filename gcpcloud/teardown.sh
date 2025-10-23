#!/usr/bin/env bash

ansible-playbook ansible-delete-deployment.yml
terraform destroy;
