# 🌾 Cropyaan – Multilingual Agriculture Chatbot Backend

Production-grade RAG chatbot API for Indian farmers. Supports Telugu, Hindi, and English.

---

## Folder Structure

```
chatbot/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── config.py             # Environment config
│   ├── routes/
│   │   ├── __init__.py
│   │   └── chat.py           # POST /chat endpoint
│   ├── services/
│   │   ├── __init__.py
│   │   ├── pipeline.py       # Core orchestration pipeline
│   │   ├── intent.py         # Keyword-based intent router
│   │   ├── rag.py            # Embedding, chunking, Qdrant ops
│   │   ├── llm.py            # Gemini Flash integration
│   │   ├── translation.py    # Multilingual translation
│   │   ├── weather.py        # Weather API (mock)
│   │   ├── market.py         # Mandi price API (mock)
│   │   └── cache.py          # In-memory response cache
│   └── utils/
│       ├── __init__.py
│       └── logger.py         # Structured logging
├── data/
│   └── agriculture_docs.json # Sample agricultural documents
├── scripts/
│   └── load_data.py          # Data loader into Qdrant
├── .env                      # Environment variables
├── requirements.txt          # Python dependencies
└── README.md
```

---

## Setup Instructions

### Prerequisites

- Python 3.10+
- Docker (for Qdrant)
- Gemini API key ([Get one here](https://aistudio.google.com/apikey))

### 1. Create virtual environment

```bash
cd chatbot
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set your Gemini API key

Edit `.env` and replace the placeholder:

```
GEMINI_API_KEY=your-actual-gemini-api-key
```

### 4. Start Qdrant

```bash
docker run -d -p 6333:6333 -p 6334:6334 --name qdrant qdrant/qdrant
```

### 5. Load sample data into Qdrant

```bash
python -m scripts.load_data
```

---

## Run Instructions

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs available at: http://localhost:8000/docs

---

## Example API Requests

### Health Check

```bash
curl http://localhost:8000/health
```

### English – RAG Query

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "How to manage water in rice cultivation?", "language": "en"}'
```

### Telugu – Crop Advisory

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "వరి సాగుకు ఎంత నీరు కావాలి?", "language": "te"}'
```

### Hindi – Crop Advisory

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "धान की खेती में पानी का प्रबंधन कैसे करें?", "language": "hi"}'
```

### Weather Query

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the weather forecast in Guntur?", "language": "en"}'
```

### Market Price Query

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the price of cotton?", "language": "en"}'
```

### Telugu – Market Price

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "మిర్చి ధర ఎంత?", "language": "te"}'
```

---

## Pipeline Flow

```
Input (te/hi/en)
    │
    ▼
┌─────────────┐
│  Translate   │──→ English
│  to English  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Check Cache │──→ HIT? → Translate back → Return
└──────┬──────┘
       │ MISS
       ▼
┌─────────────┐
│   Intent     │
│   Router     │
└──┬───┬───┬──┘
   │   │   │
   ▼   ▼   ▼
 weather price RAG
   │   │   │
   │   │   ├─ Embed query
   │   │   ├─ Search Qdrant (top_k=3)
   │   │   ├─ Build context
   │   │   └─ Call Gemini
   │   │   │
   ▼   ▼   ▼
┌─────────────┐
│  Translate   │──→ Target language
│  Response    │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Cache Store │
└──────┬──────┘
       │
       ▼
    Response
```
