FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy only requirements first (so Docker can cache this layer)
COPY req.txt /app/

# Install dependencies
RUN pip install --upgrade pip

RUN pip install --no-cache-dir -r req.txt

# Now copy the backend code
COPY .env /app/.env
COPY data/catalog/antariksh_catalog.csv /app/data/catalog/antariksh_catalog.csv
COPY data/gz2_filename_mapping.csv /app/data/gz2_filename_mapping.csv

COPY backend /app/backend

# Copy pre-downloaded model weights (if you’ve placed them in models/) 
COPY models/vit_b_16-c867db91.pth /root/.cache/torch/hub/checkpoints/vit_b_16-c867db91.pth

COPY vector_db /app/vector_db
EXPOSE 8000
ENV PYTHONUNBUFFERED=1

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
