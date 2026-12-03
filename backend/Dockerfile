FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# All dependencies ship as wheels (psycopg2-binary), so no compiler is needed.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# The source code lives in the image; nothing is mounted from the host.
COPY app/ app/
COPY run.py .

# Run as a non-privileged user
RUN useradd -m -u 1001 appuser
USER appuser

EXPOSE 8000

CMD ["python", "run.py"]
