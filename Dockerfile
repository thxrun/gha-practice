FROM python:3.14-slim AS api

WORKDIR /app
COPY app/ .

# Set by the workflow to the commit SHA, and shown by /health
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION

# Do not run as root
USER nobody
EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=5 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]

CMD ["python", "server.py"]
