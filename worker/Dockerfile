FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Add this line to flush print statements immediately (useful for logs)
ENV PYTHONUNBUFFERED=1

COPY . .

# Command to run the Worker
CMD ["python", "worker.py"]