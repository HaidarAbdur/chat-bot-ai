import time

# pyrefly: ignore [missing-import]
from google import genai
# pyrefly: ignore [missing-import]
from google.genai import types
from dataclasses import dataclass, field
from src.config import (
    API_KEY,
    MODEL_NAME,
    SYSTEM_PROMPT,
    FALLBACK_MODELS,
    MAX_RETRIES,
    RETRY_BASE_DELAY,
)

RETRYABLE_CODES = {429, 500, 502, 503, 504}

def _error_code(exc: Exception):
    code = getattr(exc, "code", None)
    if isinstance(code, int):
        return code
    text = str(exc)
    for c in RETRYABLE_CODES:
        if str(c) in text:
            return c
    return None


def _is_retryable(exc: Exception) -> bool:
    return _error_code(exc) in RETRYABLE_CODES

@dataclass
class ChatResult:
    reply: str
    sources: list[dict] = field(default_factory=list)

class Chatbot:
    def __init__(self,retriever=None):
            self.client = genai.Client(
                api_key=API_KEY,
                http_options=types.HttpOptions(
                retry_options=types.HttpRetryOptions(attempts=1)
            ),
        )
            self.retriever = retriever

    def _augment_last_user_message(self, history: list) -> tuple[list, list[dict]]:
        chunks = []
        if self.retriever is not None and history:
            last_user_message = next(
                (m["content"] for m in reversed(history) if m["role"] == "user"),
                None,
            )
            if last_user_message:
                chunks = self.retriever.retrieve(last_user_message)

        context = (
            self.retriever.format_context(chunks)
            if self.retriever is not None
            else "Tidak ada konteks dokumen yang relevan."
        )

        contents = []
        for i, msg in enumerate(history):
            role = "user" if msg["role"] == "user" else "model"
            text = msg["content"]

            if i == len(history) - 1 and msg["role"] == "user":
                text = (
                    f"KONTEKS DOKUMEN:\n{context}\n\n"
                    f"PERTANYAAN USER:\n{text}\n\n"
                    "Jawab berdasarkan konteks di atas. "
                    "Jika tidak ada di konteks, katakan tidak ditemukan."
            )

            contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=text)],
            )
        )

        return contents, chunks
        
    def _build_contents(self, history: list) -> list:
        contents = []
        for msg in history:
            role = "user" if msg["role"] == "user" else "model"
            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=msg["content"])]
                )
            )
        return contents

    def _generate(self, model: str, contents: list):
        return self.client.models.generate_content(
            model=model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT
            )
        )

    def send_message(self, history: list) -> ChatResult:
        contents, chunks = self._augment_last_user_message(history)

        last_error = None
        for cycle in range(MAX_RETRIES):
            models = [MODEL_NAME]
            models += [m for m in FALLBACK_MODELS if m != MODEL_NAME]
            for model in models:
                try:
                    response = self._generate(model, contents)
                    return ChatResult(reply=response.text, sources=chunks)
                except Exception as e:
                    last_error = e
                    if not _is_retryable(e):
                        raise RuntimeError(f"Gagal memanggil model: {e}") from e
            if cycle < MAX_RETRIES - 1:
                time.sleep(RETRY_BASE_DELAY * (2 ** cycle))
        raise RuntimeError(f"Gagal memanggil model setelah retry : {last_error}")