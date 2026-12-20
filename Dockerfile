# Base image with Python already installed
FROM python:3.12-slim

# Show logs right away and do not create .pyc files
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Folder of the app inside the container
WORKDIR /app

# Install the libraries first so Docker can cache this step
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the source code
COPY . .

# Run the app as a normal user instead of root
RUN useradd --create-home appuser
USER appuser

# Port used by the app inside the container
EXPOSE 8000

# Start the web server
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "app:app"]
