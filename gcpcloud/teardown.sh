#!/usr/bin/env bash

ansible-playbook ansible-delete-deployment.yml
terraform destroy --target=google_compute_instance.master --target=google_compute_instance.worker --target=google_compute_firewall.cluster_rules
