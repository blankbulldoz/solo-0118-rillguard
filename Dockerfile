FROM python:3.12-slim-bookworm
WORKDIR /opt/rillguard
COPY rill rill
COPY flow flow
COPY web web
COPY serve.py .
ENV RILL_HOST=0.0.0.0 PYTHONDONTWRITEBYTECODE=1
USER 65534:65534
EXPOSE 8718
CMD ["python3", "serve.py"]
