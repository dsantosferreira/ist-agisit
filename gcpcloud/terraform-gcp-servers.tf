
# Elemets of the cloud such as virtual servers,
# networks, firewall rules are created as resources
# syntax is: resource RESOURCE_TYPE RESOURCE_NAME
# https://www.terraform.io/docs/configuration/resources.html

###########  Web Servers   #############
# This method creates as many identical instances as the "count" index value
resource "google_compute_instance" "worker" {
  count = 5
  name = "worker${count.index+1}"
  machine_type = var.GCP_MACHINE_TYPE
  zone = var.GCP_ZONE

  boot_disk {
    initialize_params {
      # image list can be found at:
      # https://console.cloud.google.com/compute/images
      image = "ubuntu-2004-focal-v20240830"
    }
  }

  dynamic "attached_disk" {
    for_each = count.index == 0 ? {
      auth    = google_compute_disk.auth_db_disk.id
      group   = google_compute_disk.group_db_disk.id
      message = google_compute_disk.message_db_disk.id
    } : {}

    content {
      source      = attached_disk.value
      mode        = "READ_WRITE"
      device_name = "db-${attached_disk.key}"
    }
  }

  network_interface {
    network = "default"
    access_config {
    }
  }

  metadata = {
    ssh-keys = "ubuntu:${file("/root/.ssh/id_rsa.pub")}"
  }
  tags = ["cluster", "worker"]
}


###########  Master   #############
resource "google_compute_instance" "master" {
    name = "master"
    machine_type = var.GCP_MACHINE_TYPE
    zone = var.GCP_ZONE

    boot_disk {
        initialize_params {
        # image list can be found at:
        # https://console.cloud.google.com/compute/images
        image = "ubuntu-2004-focal-v20240830"
        }
    }

    network_interface {
        network = "default"
        access_config {
        }
    }

    metadata = {
      ssh-keys = "ubuntu:${file("/root/.ssh/id_rsa.pub")}"
    }

  tags = ["cluster", "master"]
}


resource "google_compute_disk" "auth_db_disk" {
  name  = "auth-db-disk"
  type  = "pd-standard"
  size  = 20
  zone  = var.GCP_ZONE

  lifecycle {
    prevent_destroy = true
  }
}

resource "google_compute_disk" "group_db_disk" {
  name  = "group-db-disk"
  type  = "pd-standard"
  size  = 20
  zone  = var.GCP_ZONE

  lifecycle {
    prevent_destroy = true
  }
}

resource "google_compute_disk" "message_db_disk" {
  name  = "message-db-disk"
  type  = "pd-standard"
  size  = 20
  zone  = var.GCP_ZONE

  lifecycle {
    prevent_destroy = true
  }
}