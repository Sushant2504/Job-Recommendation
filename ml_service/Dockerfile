FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies (IMPORTANT for FAISS & ML)
RUN apt-get update && apt-get install -y \
    build-essential \
    gcc \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy ML service code
COPY . .

# Expose port (if you run as API later)
EXPOSE 8001

# Run service (optional API entrypoint)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]