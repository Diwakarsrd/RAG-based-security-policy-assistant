# RAG Security Policy Assistant — containerized deployment
FROM python:3.12-slim

WORKDIR /app

# System deps for faiss / sentence-transformers
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Build the index at container build time so it's ready immediately on
# startup (re-run manually if you change the corpus without rebuilding
# the image).
RUN python src/build_index.py

EXPOSE 7860
ENV GRADIO_SERVER_NAME=0.0.0.0

# Provide your key at runtime, e.g.:
#   docker run -e GROQ_API_KEY=... -p 7860:7860 rag-security-assistant
CMD ["python", "src/app.py"]
