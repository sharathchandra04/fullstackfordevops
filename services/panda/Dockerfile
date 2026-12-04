# --- build stage: install deps into a venv ---
FROM python:3.12-slim AS builder
WORKDIR /build
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- runtime stage: slim image, non-root user, gunicorn ---
FROM python:3.12-slim
RUN useradd --create-home --uid 10001 appuser
WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" \
    APP_ENV=production \
    PORT=5000
COPY app ./app
COPY wsgi.py .
# The session file (cookie_sessions.txt) is created at runtime in /app.
RUN chown appuser:appuser /app
USER appuser
EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/public-api')"
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "wsgi:app"]
