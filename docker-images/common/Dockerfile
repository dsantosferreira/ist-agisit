# Use the official Ubuntu base image
FROM python:3

ARG COPY_FOLDER='web'

WORKDIR /usr/src/app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY ${COPY_FOLDER}/ ./

EXPOSE ${PORT:-5000}

CMD python -m flask run --host=0.0.0.0 --port=${PORT:-5000}
