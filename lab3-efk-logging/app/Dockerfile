# Python application Dockerfile
# This container runs a Python application that generates logs

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy application files
COPY main.py .
COPY requirements.txt .

# Install required Python packages
# fluent-logger: Library to send logs to Fluentd via forward protocol
RUN pip install --no-cache-dir -r requirements.txt

# Run the application
CMD ["python", "main.py"]

