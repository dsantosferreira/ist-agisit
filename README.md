# Instant Messaging Application agisit25-g7 

## Authors
- Henrique Caroço - 103860
- Sofia Du - 104195
- Daniel Ferreira - 112291

## Description
![Diagram](images/diagram.png)

The goal of the project is to provision and deploy a tiered Microservices-based containerized Web Application on a Public
Cloud provider, in our case Google Cloud. We deployed our application by using tools such as Terraform, Ansible and
Kubernetes to automate the process as seamlessly as possible.
The application consists of an instant messaging application where users are able to register in the system, login, and send
messages to other users, with support for group chats. It also supports holding messages to offline users, notifying them of the
messages when they come back online.

## Local Deployment
To run the project locally using Docker, follow these steps:

### 1. Configure environment variables
Update the environment template file (`.env_template`) with the values for the database credentials

### 2. Create the local containers

- In the root of the repository run "just start-local-docker" to start the application locally.
- To stop and remove the containers run "just stop-local"

## Cloud deployment

### 1. Configure environment variables
Update the environment template file (`.env_template`) with the values for the database credentials, the Grafana admin password and the Docker username of the registry that will be used to push the microservices and web app Docker images.

### 2. Configuration

In Google Cloud Platform:

- Create a Google Cloud project
- Enable the Google Compute Engine API
- Create a Compute Engine API key your to access the GCP service (Dashboard - IAM and Administrator - Service Account - Manage Keys - Create a new Key - Export JSON) and save it in the folder you desire.

Next, in the gcpcloud/terraform-gcp-variables.tf file, replace the variable "GCP_PROJECT_ID" with the project ID, found in the project's dashboard. Update the "CREDENTIALS_FILE" variable as well, with the path to your Compute Engine API key.

### 3. Deploy the application

- In the root of the repository run "just deploy". You will be prompted to select a location and password for the ssh key. Press enter whenever prompted.
- After the ansible playbooks stop running, check the output of the file "gcpcloud/gcphosts" and select an IP address of one of the workers. You can access the website by accessing "http://<WORKER_IP>:30510" and the Grafana service by accessing "http://<WORKER_IP>:30511"
- If you want to test the database persistence in the root of the repository run "just teardown-gcp" followed by "just stop-gcp" and "just deploy" once again. When the application is deployed you will observe that the data remains persistent. Finally remove the Google Persistent Disks manually in the Google Cloud website whenever you want to destroy them and shut down the infrastructure with "just teardown-gcp".

## Application screenshots

### Login page
![Diagram](images/login_page.png)

### Main page
![Diagram](images/main_page.png)

### Create a new chat 
![Diagram](images/start_new_chat.png)

### Grafana Dashboard 
![Diagram](images/grafana_dashboard.png)