import os
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

load_dotenv()

API_KEY = (
    os.getenv("GEMINI_API_KEY") 
    or os.getenv("gemini_api_key") 
    or os.getenv("API_KEY") 
    or os.getenv("api_key")
)

MODEL_NAME = (
    os.getenv("MODEL_NAME") 
    or os.getenv("model_name") 
    or "gemini-3.6-flash"
)

FALLBACK_MODELS = [
    m.strip()
    for m in (os.getenv("FALLBACK_MODELS") or "gemini-3.1-flash-lite").split(",")
    if m.strip()
]

CHROMA_DIR = os.getenv("CHROMA_DIR") or "./db/chroma/db"
EMBEDDING_MODEL=os.getenv("EMBEDDING_MODEL") or "models/gemini-embedding-001"
RETRIEVAL_K=int(os.getenv("RETRIEVAL_K") or "3")

MAX_RETRIES = int(os.getenv("MAX_RETRIES") or "3")
RETRY_BASE_DELAY = float(os.getenv("RETRY_BASE_DELAY") or "1.5")

SYSTEM_PROMPT = (
    os.getenv("SYSTEM_PROMPT") 
    or os.getenv("system_prompt") 
    or (
        "Kamu adalah asisten AI yang ramah, cerdas, dan sopan. Bantu user sebaik mungkin."
        "Jawablah pertanyaan user berdasarkan KONTEKS DOKUMEN yang diberikan."
        "Jika informasi tidak tersedia di konteks, katakan dengan jujur bahwa informasi tersebut tidak ditemukan di dokumen. Jangan mengarang jawaban"
        "Sebutkan sumber dokumen yang kamu gunakan bila relevan"
    )
)

def validate_config():
    if not API_KEY:
        raise ValueError("API KEY tidak ditemukan di .env")
