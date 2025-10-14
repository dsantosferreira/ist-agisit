# Use the official Ubuntu base image
FROM postgres:15

# Prevent interactive prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive

# Update package lists and install ansible
RUN apt-get update

# Install facilities
RUN apt-get install -y supervisor openssh-server iputils-ping

# Install python and package for ansible postgresql module
RUN apt-get install -y python3 python3-pip python3-psycopg2

# Create directories for supervisor and sshd
RUN mkdir -p /var/run/sshd /var/log/supervisor

# Copy supervisor config
COPY docker-images/databases/supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Clean cache packages
RUN apt-get clean all && \
    rm -rf /var/lib/apt/lists/*

# Adding our new-ly generated key to authorized keys
ADD ssh-keys/id_rsa.pub /root/.ssh/authorized_keys

# Set working directory
WORKDIR /root

# Supervisor is our "init". Launches ssh and waits forever.
CMD ["/usr/bin/supervisord"]
