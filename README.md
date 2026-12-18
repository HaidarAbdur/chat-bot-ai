# Chatbot AI — RAG (Python)

Chatbot AI berbasis Python dengan arsitektur Retrieval-Augmented Generation (RAG) menggunakan **Google Gemini API**, **ChromaDB**, dan **FastAPI**. Mendukung antarmuka web maupun terminal (CLI) serta mengingat konteks percakapan selama sesi berlangsung.

## Fitur
- **RAG (Retrieval-Augmented Generation)**: menjawab pertanyaan berdasarkan dokumen PDF lokal yang sudah di-index ke ChromaDB (`ingest.py`).
- **Web UI & CLI**: bisa dijalankan sebagai web app (FastAPI + static frontend) atau lewat terminal (`src/main.py`).
- **Sumber Referensi**: menampilkan sumber dokumen yang diambil oleh retriever pada setiap jawaban.
- **Retry & Fallback Model**: otomatis mencoba ulang dengan exponential backoff dan fallback ke model cadangan saat terjadi error sementara (429/5xx).
- **Riwayat Percakapan**: menyimpan konteks chat dalam satu sesi (`ConversationMemory`) dengan fitur reset.
- **Konfigurasi Aman**: API key dan parameter model dikelola melalui file `.env`.

## Struktur Projek
```
chatbot-ai/
├── README.md
├── PRD.md
├── DESIGN.md
├── requirements.txt
├── .env.example
├── .gitignore
├── ingest.py               # ekstrak PDF, chunking, dan simpan embedding ke ChromaDB
├── data/                   # folder dokumen PDF sumber (di-ignore git)
├── db/                     # penyimpanan lokal ChromaDB (di-ignore git)
├── src/
│   ├── app.py              # FastAPI server & REST API (/api/chat, /api/reset, /api/history)
│   ├── main.py             # entry point CLI
│   ├── chatbot.py          # orkestrasi RAG prompt, Gemini API client, retry & fallback
│   ├── retriever.py        # pencarian semantic similarity di ChromaDB
│   ├── memory.py           # manajemen riwayat percakapan per sesi
│   └── config.py           # load & validasi konfigurasi dari .env
├── static/                 # frontend web (HTML, CSS, JS)
└── test/
    └── test_chatbot.py     # unit test (memory, retriever, chatbot mock, FastAPI endpoint)
```

## Persiapan

1. **Masuk ke folder projek**
   ```bash
   cd chatbot-ai
   ```

2. **Buat dan aktifkan virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate      # Linux/Mac
   venv\Scripts\activate         # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Buat file `.env`**
   ```bash
   cp .env.example .env
   ```
   Isi `GEMINI_API_KEY` dengan API key dari [Google AI Studio](https://aistudio.google.com/apikey).

5. **Siapkan & Index Dokumen PDF (opsional jika `db/chroma/db` sudah ada)**
   Letakkan file PDF di folder `data/`, lalu jalankan:
   ```bash
   python ingest.py
   ```

## Menjalankan Aplikasi

### Mode Web (FastAPI)
```bash
uvicorn src.app:app --reload
```
Buka browser di `http://127.0.0.1:8000`.

### Mode Terminal (CLI)
```bash
python -m src.main
```
Perintah khusus di CLI:
- `/reset` — hapus riwayat percakapan
- `/exit` — keluar dari program

## Menjalankan Test
```bash
python -m pytest -v
```
(Jika belum mengaktifkan venv, gunakan `./venv/bin/python -m pytest -v`.)
