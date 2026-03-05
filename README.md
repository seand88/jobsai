# JobsAI: AI-Powered Remote-Only Job Search Engine

JobsAI is a specialized search engine that uses AI to automatically classify job listings and filter for **strictly remote-only** positions. It helps job seekers bypass "hybrid" or "on-site" noise.

## Tech Stack

- **Backend:** Python 3.14 (FastAPI, Uvicorn)
- **AI Agent:** Google Gemini 2.5 Flash (via `google-genai`)
- **Search Engine:** Elasticsearch 8.x
- **Frontend:** HTML5, Bootstrap 5, Vanilla JavaScript
- **Infrastructure:** Docker Compose

## Project Structure

- `app.py`: The FastAPI web server and Search API.
- `agent.py`: The AI Classifier Agent that analyzes job text using Gemini.
- `ingest.py`: A data pipeline script that reads job listings, classifies them, and indexes remote ones into Elasticsearch.
- `search.py`: A CLI-based search tool for testing.
- `templates/index.html`: The modern web UI for the search engine.
- `jobs.json`: Sample job data for demonstration.
- `docker-compose.yml`: Config for running Elasticsearch locally.

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running.
- Python 3.9+ installed.
- A [Gemini API Key](https://aistudio.google.com/app/apikey).

## Setup & Running

### 1. Configure Environment
Rename or edit the `.env` file and add your Gemini API key:
```bash
GEMINI_API_KEY=your_actual_api_key
ELASTICSEARCH_URL=http://localhost:9200
```

### 2. Start Elasticsearch
Start the local search database:
```bash
docker compose up -d
```
*Note: Wait a few seconds for Elasticsearch to fully initialize before running the ingestion script.*

### 3. Initialize Python Environment
Create a virtual environment and install the required dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Ingest & Classify Data
Run the ingestion script to process the sample jobs. This script uses the AI agent to skip hybrid/on-site roles and only index remote ones:
```bash
python ingest.py
```

### 5. Launch the Search Engine (Web UI)
Start the FastAPI web server:
```bash
python app.py
```
**Access the UI at:** [http://localhost:8000](http://localhost:8000)

### 6. Search via CLI (Alternative)
You can also search directly from your terminal:
```bash
python search.py "frontend"
```

## Troubleshooting

- **Elasticsearch Connection Error:** Ensure Docker is running and the `elasticsearch` container is healthy (`docker ps`).
- **400 Bad Request (Media Type):** Ensure you are using the `elasticsearch<9.0.0` client as specified in `requirements.txt` to maintain compatibility with the version 8 server.