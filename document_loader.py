import os
from langchain_core.documents import Document
import pypdf
import docx2txt

def load_txt(file_path: str) -> str:
    """Reads a plain text file."""
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def load_pdf(file_path: str) -> str:
    """Extracts text from a PDF file using pypdf."""
    text = ""
    with open(file_path, "rb") as f:
        reader = pypdf.PdfReader(f)
        for page_num in range(len(reader.pages)):
            page = reader.pages[page_num]
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def load_docx(file_path: str) -> str:
    """Extracts text from a DOCX file using docx2txt."""
    try:
        return docx2txt.process(file_path)
    except Exception as e:
        raise RuntimeError(f"Error reading docx file {file_path}: {e}")

def load_document(file_path: str) -> Document:
    """
    Loads a document from the local path and returns a LangChain Document.
    Supports PDF, DOCX, and TXT/code files.
    """
    filename = os.path.basename(file_path)
    _, ext = os.path.splitext(filename)
    ext = ext.lower()
    
    if ext == ".pdf":
        content = load_pdf(file_path)
    elif ext in [".docx", ".doc"]:
        content = load_docx(file_path)
    elif ext in [".txt", ".md", ".py", ".c", ".cpp", ".java"]:
        content = load_txt(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}")
        
    return Document(
        page_content=content,
        metadata={
            "source": file_path,
            "filename": filename
        }
    )
