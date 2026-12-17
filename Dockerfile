# ---------------------------------------------------------------
# Dockerfile: ShelfWise Library Management System (Flask web app)
# ---------------------------------------------------------------

# 1. Base image: a small official Python image
FROM python:3.12-slim

# 2. Python settings: no .pyc files, print logs immediately
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. Working directory inside the container
WORKDIR /app

# 4. Install dependencies first (this layer is cached until requirements.txt changes)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the application source code
COPY . .

# 6. Run as a non-root user for better security
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

# 7. Document the port the app listens on
EXPOSE 5000

# 8. Let Docker check whether the app (and its database link) is healthy
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

# 9. Start the app with Gunicorn (a production web server), 2 workers
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "wsgi:app"]
