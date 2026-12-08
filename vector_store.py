import os
from typing import List, Dict, Any, Tuple
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

from utils.config import Config
from rag.document_loader import load_document

# Absolute paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_FAISS_DIR = os.path.join(BASE_DIR, "vectorstore", "db_faiss")
DATA_DIR = os.path.join(BASE_DIR, "data")

# Create data and vectorstore directories if they don't exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(os.path.dirname(DB_FAISS_DIR), exist_ok=True)

def build_vector_store(file_paths: List[str]) -> bool:
    """
    Given a list of file paths, load them, chunk them,
    embed them, and save to a local FAISS index.
    """
    if not file_paths:
        return False
        
    documents = []
    for path in file_paths:
        try:
            doc = load_document(path)
            # Make sure we don't index empty documents
            if doc.page_content.strip():
                documents.append(doc)
        except Exception as e:
            print(f"Error loading document {path}: {e}")
            
    if not documents:
        return False
        
    # Split documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    chunks = text_splitter.split_documents(documents)
    
    if not chunks:
        return False
        
    # Create embeddings and vector store
    embeddings = Config.get_embeddings()
    vectorstore = FAISS.from_documents(chunks, embeddings)
    
    # Save locally
    vectorstore.save_local(DB_FAISS_DIR)
    return True

def load_vector_store() -> FAISS:
    """Loads the local FAISS index if it exists, else returns None."""
    if not os.path.exists(os.path.join(DB_FAISS_DIR, "index.faiss")):
        return None
    try:
        embeddings = Config.get_embeddings()
        return FAISS.load_local(DB_FAISS_DIR, embeddings, allow_dangerous_deserialization=True)
    except Exception as e:
        print(f"Error loading FAISS index: {e}")
        return None

def retrieve_context(query: str, k: int = 4) -> Tuple[str, List[Dict[str, Any]]]:
    """
    Retrieves the top-k chunks for a query and returns:
    1. A formatted context string.
    2. A list of metadata dicts representing citations.
    """
    vectorstore = load_vector_store()
    if not vectorstore:
        return "No document context available. Please upload a lab manual first.", []
        
    docs = vectorstore.similarity_search(query, k=k)
    
    context_parts = []
    citations = []
    
    for i, doc in enumerate(docs):
        filename = doc.metadata.get("filename", "Unknown Source")
        content = doc.page_content.strip()
        context_parts.append(f"--- Document chunk {i+1} [Source: {filename}] ---\n{content}")
        citations.append({
            "filename": filename,
            "source": doc.metadata.get("source", ""),
            "snippet": content[:150] + "..."
        })
        
    context_str = "\n\n".join(context_parts)
    return context_str, citations
