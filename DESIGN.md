# DESIGN — Chatbot AI RAG (Python)

## 1. Ringkasan Arsitektur
Aplikasi ini adalah chatbot berbasis **Retrieval-Augmented Generation (RAG)** dengan dua antarmuka (**FastAPI Web UI** dan **CLI**):
1. Dokumen PDF di-ekstrak, dibersihkan, dipecah menjadi chunk, lalu di-embed ke **ChromaDB** melalui `ingest.py`.
2. Saat user mengirim pertanyaan, `Retriever` mencari top-`k` chunk paling relevan dari ChromaDB menggunakan cosine distance.
3. `Chatbot` menyisipkan konteks dokumen hasil retrieval ke pesan user terakhir, mengirim riwayat percakapan ke **Google Gemini API**, dan melakukan retry/fallback jika terjadi error sementara.
4. `ConversationMemory` menyimpan riwayat percakapan dalam sesi berjalan, dan melakukan rollback pesan terakhir jika panggilan model gagal.

```
[Dokumen PDF (data/)]
        │  ingest.py (PyMuPDF + RecursiveCharacterTextSplitter)
        ▼
[ChromaDB (db/chroma/db)]
        ▲  retrieve(query, k)
        │
User ──► app.py / main.py ──► chatbot.py ──► Google Gemini API
              │                    │
              ▼                    ▼
          memory.py         ChatResult(reply, sources)
```

## 2. Struktur Folder

```
chatbot-ai/
├── README.md
├── PRD.md
├── DESIGN.md
├── requirements.txt
├── .env.example
├── .gitignore
├── ingest.py              # pipeline offline: load PDF, chunking, embedding ke ChromaDB
├── src/
│   ├── config.py          # load & validasi env variable
│   ├── memory.py          # kelola riwayat percakapan (in-memory per sesi)
│   ├── retriever.py       # wrapper ChromaDB + GoogleGenerativeAIEmbeddings
│   ├── chatbot.py         # augmentasi prompt RAG, Gemini client, retry & fallback
│   ├── app.py             # FastAPI endpoints & static file serving
│   └── main.py            # loop percakapan CLI
├── static/                # HTML, CSS, JS untuk web UI
└── test/
    └── test_chatbot.py    # unit test terisolasi (mock retriever/model & TestClient)
```

## 3. Komponen & Tanggung Jawab

### `ingest.py`
- Membersihkan header/footer PDF (crop 10% atas & bawah per halaman via PyMuPDF).
- Memecah teks menjadi chunk (`chunk_size=1000`, `chunk_overlap=150`) dengan `RecursiveCharacterTextSplitter`.
- Membuat embedding (`models/gemini-embedding-001`) secara bertahap (batch 50) dan menyimpannya ke `db/chroma/db` dengan metric `cosine`.

### `src/config.py`
- Membaca `.env` menggunakan `python-dotenv`.
- Menyediakan konfigurasi `API_KEY`, `MODEL_NAME`, `FALLBACK_MODELS`, `CHROMA_DIR`, `EMBEDDING_MODEL`, `RETRIEVAL_K`, `MAX_RETRIES`, `RETRY_BASE_DELAY`, dan `SYSTEM_PROMPT`.
- `validate_config()` memastikan `API_KEY` tersedia sebelum chatbot berjalan.

### `src/memory.py`
- Kelas `ConversationMemory` menyimpan list pesan `{"role": "user"|"assistant", "content": "..."}`.
- Method: `add_message()`, `get_history()`, `clear()`, dan `remove_last_message()` untuk rollback saat request gagal.

### `src/retriever.py`
- Kelas `Retriever` menghubungkan `Chroma` dengan `GoogleGenerativeAIEmbeddings`.
- `retrieve(query, k)` mengembalikan list dict berisi `content`, `source`, `score`, dan `page`.
- `format_context(chunks)` memformat chunk menjadi blok teks terstruktur untuk prompt LLM.

### `src/chatbot.py`
- Kelas `Chatbot` membungkus `google.genai.Client`.
- `_augment_last_user_message(history)` mengambil konteks dari `Retriever` berdasarkan pesan user terakhir dan menggabungkannya ke prompt.
- `send_message(history)` mengembalikan `ChatResult(reply, sources)` dengan mekanisme retry (`429, 500, 502, 503, 504`), exponential backoff, dan fallback antar model.

### `src/app.py` & `src/main.py`
- `src/app.py`: menyediakan `POST /api/chat`, `POST /api/reset`, `GET /api/history`, dan `GET /` untuk menyajikan `static/index.html`.
- `src/main.py`: menyediakan loop CLI interaktif dengan perintah `/reset` dan `/exit`, serta menampilkan sumber dokumen di terminal.

## 4. Pilihan Teknologi
- **Bahasa**: Python 3.10+
- **LLM & Embedding**: Google Gemini (`google-genai`, `langchain-google-genai`)
- **Vector Database**: ChromaDB (`chromadb`, `langchain-community`)
- **PDF Parsing & Splitting**: PyMuPDF (`fitz`), `langchain-text-splitters`
- **Web Backend**: FastAPI + Uvicorn
- **Testing**: `pytest` + `fastapi.testclient.TestClient` + `unittest.mock`

## 5. Penanganan Error & Keamanan
- **API Key**: disimpan di `.env` dan di-ignore oleh `.gitignore` bersama folder `db/` dan `data/`.
- **Error Handling**: kegagalan pemanggilan model di-rollback dari `ConversationMemory` agar history tidak rusak.
- **Test Isolasi**: unit test menggunakan `MagicMock` dan `monkeypatch` sehingga tidak memanggil API eksternal.
