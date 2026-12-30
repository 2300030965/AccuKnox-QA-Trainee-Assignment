FROM python:3.13-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends fortune-mod fortunes-min cowsay && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY server.py wisecow.sh ./
USER 10001:10001
EXPOSE 4499
CMD ["python", "-B", "server.py"]
