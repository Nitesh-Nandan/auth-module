# Use an official Python runtime as a parent image
FROM python:3.12-slim

# Set the working directory in the container
WORKDIR /app

# Install uv
RUN pip install uv

# Copy project configuration and readme for dependency installation
COPY pyproject.toml uv.lock README.md ./

# Install dependencies
RUN uv sync --no-cache

# Copy the rest of the application's code
COPY . .

# Expose the port the app runs on
EXPOSE 80

# Run the application
CMD ["/app/.venv/bin/uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80"] 