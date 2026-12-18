from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from dotenv import load_dotenv
from src.config import (
    API_KEY,
    CHROMA_DIR,
    EMBEDDING_MODEL,RETRIEVAL_K,
)

load_dotenv()

class Retriever:
    def __init__(self, persist_directory=CHROMA_DIR, embedding_model=EMBEDDING_MODEL):
        self.embedding = GoogleGenerativeAIEmbeddings(
            model=embedding_model,
            google_api_key=API_KEY,
        )
        self.db = Chroma(
            persist_directory=persist_directory,
            embedding_function=self.embedding,
            collection_metadata={"hnsw:space": "cosine"},
        )
#  mengubah pertanyaan user menjadi vector dan mencari kesamaan di database
    def retrieve(self, query: str, k: int = RETRIEVAL_K) -> list[dict]:
        results = self.db.similarity_search_with_score(query, k=k)

        chunks = []
        for doc, score in results:
            chunks.append(
                {
                    "content": doc.page_content,
                    "source": doc.metadata.get("source", "unknown"),
                    "score": float(score),
                    "page": doc.metadata.get("page"),
                }
            )
        return chunks

    @staticmethod
    def format_context(chunks: list[dict]) -> str:
        if not chunks:
            return "Tidak ada konteks dokumen yang relevan."

        lines = []
        for i, chunk in enumerate(chunks, start=1):
            lines.append(
                f"[{i}] Sumber: {chunk['source']} (hal. {chunk.get('page','?')})\n{chunk['content']}"
            )
        return "\n\n".join(lines)
# Apa itu LAN?
# Apa itu topologi jaringan? Jelaskan dan sebutkan jenis nya.
# Bagaimana konsep dasar DNS itu bekerja?
# Bagaimana konsep dasar VLAN itu bekerja?
# Bagaimana cara melakukan perhitungan subnetting dalam jaringan?
# Apa yang dimaksud Problem Solving?
# Bagaimana cara kerja jaringan lokal?
    
