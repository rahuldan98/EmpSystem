FROM redhat/ubi9:latest

# Install Python 3.11 and pip
RUN dnf install -y python3 python3-pip && \
    dnf clean all

WORKDIR /app

COPY requirement.txt .
RUN pip install --no-cache-dir -r requirement.txt

COPY . .

EXPOSE 9003
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "9003"]
