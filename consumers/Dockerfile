FROM python:3.12.8-slim-bookworm
WORKDIR /app
COPY consumers/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY consumers /app/consumers
CMD ["python", "-u", "-m", "consumers.decision_writer"]
