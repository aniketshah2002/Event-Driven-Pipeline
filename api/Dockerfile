# Use a lightweight Python image
FROM python:3.9-slim

# Set the working directory inside the container
WORKDIR /app

# Copy requirements and install them
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the code
COPY . .

# Command to run the API
# We use host 0.0.0.0 so Docker can "see" it from outside
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]