FROM python:3.9-slim

WORKDIR /app

# Install system dependencies if any are needed (e.g. build-essential for passlib/bcrypt if required, but pre-built wheels exist)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy configuration and project files
COPY pyproject.toml .

# Install dependencies using pip
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -e .

# Copy application source code
COPY src ./src

EXPOSE 8000

# Run the application using the app entrypoint module
CMD ["python", "-m", "src.app"]
