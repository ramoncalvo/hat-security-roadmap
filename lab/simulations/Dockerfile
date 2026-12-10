FROM python:3.12-slim

WORKDIR /sim
COPY *.py ./

# Uso: docker compose --profile sim run --rm sim <script.py> [args]
ENTRYPOINT ["python"]
CMD ["--help"]
