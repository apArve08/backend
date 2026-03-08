FROM python:3.11-slim

WORKDIR /app

# Copy requirements first to leverage Docker cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Cloud Run defaults to port 8080 if not specified
ENV PORT=8080
EXPOSE 8080

# Start the FastAPI application
CMD uvicorn main:app --host 0.0.0.0 --port ${PORT}
