#!/usr/bin/env bash

worker_count=$(terraform output worker_count);
echo "$worker_count";

rm -f gcphosts;
touch gcphosts;

master_line=$(terraform output )
hostnames=()

echo "master    ansible_host=$(terraform output --raw master) ansible_user=ubuntu ansible_connection=ssh" >> gcphosts

for i in $(seq 0 $((worker_count - 1))); do
    arr=($(terraform output --json worker_IPs | jq -r ".[$i]"))
    hostnames+=("${arr[0]}")
    echo "${arr[0]}    ansible_host=${arr[2]} ansible_user=ubuntu ansible_connection=ssh" >> gcphosts
done

echo "" >> gcphosts
echo "[workers]" >> gcphosts

for i in $(seq 0 $((worker_count - 1))); do
    echo "${hostnames[$i]}" >> gcphosts
done

echo "" >> gcphosts
echo "[targets]" >> gcphosts
echo "master" >> gcphosts

for i in $(seq 0 $((worker_count - 1))); do
    echo "${hostnames[$i]}" >> gcphosts
done

