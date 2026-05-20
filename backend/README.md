# BookMatch AI Backend (RAG Book Recommendation)

Backend ini adalah implementasi **RAG Book Recommendation System** berbasis:
- **LLM**: DeepSeek API (OpenAI-compatible)
- **Database**: PostgreSQL
- **Retrieval**: Semantic similarity dari embedding buku
- **Dataset**: Goodreads JSONL (`backend/dataset`)

## 1. Arsitektur Singkat

1. Dataset Goodreads di-ingest ke PostgreSQL table `books`.
2. Tiap buku dibuat embedding menggunakan `sentence-transformers/all-MiniLM-L6-v2`.
3. Embedding disimpan di table `book_embeddings`.
4. Saat user chat:
   - Query user di-embed
   - Kandidat buku di-retrieve berdasarkan semantic similarity
   - DeepSeek membuat jawaban natural-language dari shortlist hasil retrieval
5. Riwayat chat disimpan di `chat_sessions` dan `chat_messages`.

## 2. Struktur Folder

```txt
backend/
├── app/
│   ├── api/
│   │   ├── books.py
│   │   ├── chat.py
│   │   └── system.py
│   ├── core/
│   │   ├── config.py
│   │   └── database.py
│   ├── models/
│   │   └── schemas.py
│   ├── rag/
│   │   ├── embeddings.py
│   │   ├── generator.py
│   │   └── retriever.py
│   ├── services/
│   │   ├── books_service.py
│   │   ├── ingest_service.py
│   │   └── recommendation_service.py
│   └── main.py
├── dataset/
├── scripts/
│   ├── init_db.py
│   └── ingest_books.py
├── .env
├── .env.example
└── requirements.txt
```

## 3. Environment Variables

Gunakan `.env` (sudah tersedia):

```env
DEEPSEEK_API_KEY=...
DEEPSEEK_API_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-v4-flash

DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=pi-jio
```

Opsional tambahan:

```env
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_BATCH_SIZE=64
DEFAULT_TOP_K=5
MAX_RETRIEVAL_CANDIDATES=2500
MAX_HISTORY_MESSAGES=8
```

## 4. Setup

Jalankan dari folder `backend`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Jika sebelumnya sempat install dependency yang bentrok (contoh `numpy 2.x`, `transformers 5.x`, atau `sentence-transformers 5.x`), jalankan reset ringan ini:

```bash
pip install --upgrade --force-reinstall -r requirements.txt
```

Jika masih error, reset total venv:

```bash
deactivate 2>/dev/null || true
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Inisialisasi DB

```bash
python3 scripts/init_db.py
```

Atau lewat API setelah server jalan:

```bash
curl -X POST http://127.0.0.1:8000/admin/init-db
```

## 6. Ingest Dataset

Dataset Goodreads sangat besar, jadi disarankan mulai sample dulu:

```bash
python3 scripts/ingest_books.py --limit-per-file 2000 --batch-size 256
```

Full ingest (lama dan berat CPU/RAM/DB):

```bash
python3 scripts/ingest_books.py --limit-per-file 0 --batch-size 256
```

Ingest file tertentu saja:

```bash
python3 scripts/ingest_books.py --only-files goodreads_books_romance.json --limit-per-file 5000
```

## 7. Menjalankan Server

```bash
uvicorn app.main:app --reload
```

Server default: `http://127.0.0.1:8000`

## 8. API Endpoint

### Health

```http
GET /health
```

### List Books

```http
GET /api/books?page=1&page_size=20&q=thriller
```

### Book Detail

```http
GET /api/books/{book_id}
```

### Chat Recommendation

```http
POST /api/chat
Content-Type: application/json
```

Body:

```json
{
  "message": "Aku suka thriller dengan plot twist dan pace cepat",
  "session_id": null,
  "top_k": 5
}
```

Response (ringkas):

```json
{
  "session_id": "f6f3351b-16e2-4e1f-a36c-5efcc9f3ef49",
  "reply": "...",
  "recommendations": [
    {
      "book": {
        "id": 123,
        "title": "..."
      },
      "score": 0.79,
      "reason": "Genre kuat: ... | Rating Goodreads: ..."
    }
  ]
}
```

### Perilaku Intent Chat

Sistem chat sekarang punya intent routing agar response lebih natural:

- Sapaan / small talk (`hallo`, `apa kabar`, `makasih`):
  - Dibalas natural, `recommendations` akan kosong.
- Di luar konteks buku (`soal mtk`, `coding`, dll):
  - Dibalas bahwa assistant fokus ke rekomendasi buku, `recommendations` kosong.
- Permintaan buku / preferensi bacaan:
  - Baru menjalankan retrieval + DeepSeek generation.

### Trigger Ingest via API

```http
POST /admin/ingest?limit_per_file=2000&batch_size=256
```

## 9. Catatan Penting

- Retrieval memakai embedding lokal (`sentence-transformers`) dan scoring cosine similarity.
- Generation memakai DeepSeek model yang di-set di `DEEPSEEK_MODEL`.
- Model legacy `deepseek-chat` dijadwalkan deprecated pada **24 Juli 2026**; default project ini memakai `deepseek-v4-flash`.
- Untuk production, gunakan:
  - connection pooling terpisah (PgBouncer)
  - observability/logging
  - auth + rate-limit
  - worker queue untuk ingest besar

## 10. Quick Test Flow

1. `python3 scripts/init_db.py`
2. `python3 scripts/ingest_books.py --limit-per-file 1000`
3. `uvicorn app.main:app --reload`
4. `POST /api/chat`
