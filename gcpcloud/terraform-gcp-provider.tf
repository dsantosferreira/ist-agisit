# Terraform google cloud multi tier deployment

# check how configure the provider here:
# https://www.terraform.io/docs/providers/google/index.html
provider "google" {
    credentials = file(<your_project_key_here>)
    project = var.GCP_PROJECT_ID
    zone = var.GCP_ZONE
}
