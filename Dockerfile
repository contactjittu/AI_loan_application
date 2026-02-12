# AI Loan Application Processor
FROM python:3.11-slim

WORKDIR /app

# Copy project structure
COPY Project/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY Project/ ./

# Run from /app (Project contents) so config and .env resolve
ENV PYTHONUNBUFFERED=1
CMD ["python", "main.py"]
