from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import fitz
import re
from langchain_community.vectorstores import Chroma
from dotenv import load_dotenv
import time

load_dotenv()

def clean_pdf(file_path):
    doc = fitz.open(file_path)
    pages = []
    for page_num, page in enumerate(doc, start=1):
        rect = page.rect
        clip_area = fitz.Rect(rect.x0, rect.y0 + (rect.height * 0.1), 
                              rect.x1, rect.y1 - (rect.height * 0.1))
        teks = page.get_text("text", clip=clip_area)
        teks = re.sub(r'(?<!\n)\n(?!\n)', ' ', teks).strip()
        if teks :
            pages.append(Document(page_content=teks, metadata={"source": file_path, "page": page_num}))

    return pages

def load_cleaned_documents(paths: list[str]):
    documents = []
    
    for path in paths:
        documents.extend(clean_pdf(path))

    return documents

def chunking(documents, chunk_size=1000, chunk_overlap=150):
    print("Splitting documents into chunk")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    chunks= text_splitter.split_documents(documents)

    if chunks:
        for i, c in enumerate(chunks[:5]):
            print(f'\nChunk {i+1}:')
            print(f"Source: {c.metadata['source']}")
            print(f"length: {len(c.page_content)} characters")
            print(f'Content: ')
            print("-"*50)

        if len(chunks)>5:
            print(f'\n... and {len(chunks)-5 } more chunks')
    
    return chunks

def create_db_vector(chunks, persist_directory="db/chroma/db"):
    print("Creating embedding and storing in chromaDB")
    
    embedding_model = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

    batch_size = 50
    vectorstore = None

    print("Creating vector store")
    for i in range(0, len(chunks), batch_size):
        batch_chunks = chunks[i:i+batch_size]
        print(f"Processing batch {i//batch_size+1}/{(len(chunks)//batch_size)+1}")
        
        if vectorstore is None:
            vectorstore = Chroma.from_documents(
                documents=batch_chunks,
                embedding=embedding_model,
                persist_directory=persist_directory,
                collection_metadata={"hnsw:space": "cosine"}
            )
        else:
            vectorstore.add_documents(batch_chunks)
        
        if i+batch_size < len(chunks):
            print("Waiting 60s for rate limit...")
            time.sleep(60)
    
    print(f"Vector store created and save to {persist_directory}")

    return vectorstore

def main():
    paths = [
         "data/Dasar-Teknik-Jaringan-Komputer-dan-Telekomunikasi-BS-KLS-X.pdf",
         "data/Informatika-Kelas-X-SMK.pdf",
         "data/Modul Praktikum Jaringan Komputer.pdf",
    ]
    # baca dokumen
    document = load_cleaned_documents(paths)

    # chunking
    chunks = chunking(document)

    # vector db
    vectorstore = create_db_vector(chunks)

if __name__ == "__main__":
    main()