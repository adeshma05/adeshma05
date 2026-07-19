# Industrial IoT - Edge Gateway Dockerfile
# Multi-stage build for edge deployment

# ============================================================================
# Base Stage
# ============================================================================
FROM python:3.11-slim as base

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV PIP_NO_CACHE_DIR=off

# Install system dependencies for edge devices
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    libmosquitto1 \
    libmosquittopp1 \
    && rm -rf /var/lib/apt/lists/*

# ============================================================================
# Development Stage
# ============================================================================
FROM base as development

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --user -r requirements.txt

# Copy application code
COPY . .

# Expose ports
EXPOSE 8000

# Run development server
CMD ["python", "main.py"]

# ============================================================================
# Production Stage (for x86_64)
# ============================================================================
FROM base as production

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 iiot && chown -R iiot:iiot /app
USER iiot

# Expose ports
EXPOSE 8000

# Run production server
CMD ["python", "main.py"]

# ============================================================================
# ARM64 Stage (for Raspberry Pi, Jetson, etc.)
# ============================================================================
FROM python:3.11-slim as arm64

# This stage is for ARM64 devices like Raspberry Pi
# Use this with: docker build --platform linux/arm64 -t iiot-edge-gateway:arm64 .

WORKDIR /app

# Install system dependencies for ARM
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    libmosquitto1 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 iiot && chown -R iiot:iiot /app
USER iiot

# Expose ports
EXPOSE 8000

# Run production server
CMD ["python", "main.py"]
