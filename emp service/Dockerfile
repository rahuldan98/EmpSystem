FROM redhat/ubi9:latest

# Install Python 3.11 and pip
RUN dnf install -y python3.11 python3-pip && \
    dnf clean all

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirement.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirement.txt

# Copy application code
COPY . .

# Create non-root user for security
RUN useradd -m appuser
USER appuser

# Expose port
EXPOSE 9001

# Run FastAPI app
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "9001"]
