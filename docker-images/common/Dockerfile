# Use the official Python base image
FROM python:3

ARG COPY_FOLDER='web'

WORKDIR /usr/src/app

RUN mkdir -p /tmp/prometheus

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Install gunicorn if not already in requirements.txt
RUN pip install --no-cache-dir gunicorn

COPY ${COPY_FOLDER}/ ./

EXPOSE ${PORT:-5000}

# Use gunicorn with production settings
CMD gunicorn --bind 0.0.0.0:${PORT:-5000} \
    --workers 4 \
    --threads 2 \
    --access-logfile - \
    --error-logfile - \
    --timeout 120 \
    "app:app"