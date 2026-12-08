import os
import sys

def check_imports():
    print("Checking library imports...")
    required_libs = {
        "gradio": "Gradio UI",
        "faiss": "FAISS Vector Store",
        "langchain": "LangChain Framework",
        "langgraph": "LangGraph Workflow Manager",
        "crewai": "CrewAI Agents",
        "sentence_transformers": "Sentence Transformers Embeddings",
        "pypdf": "PyPDF Reader",
        "docx2txt": "DOCX Reader",
        "dotenv": "Dotenv Manager"
    }
    
    missing = 0
    for lib, name in required_libs.items():
        try:
            __import__(lib)
            print(f"  [OK] {name} ('{lib}') is installed.")
        except ImportError:
            print(f"  [MISSING] {name} ('{lib}') is MISSING.")
            missing += 1
            
    return missing

def check_files():
    print("\nChecking project files...")
    required_files = [
        "requirements.txt",
        ".env",
        "utils/config.py",
        "rag/document_loader.py",
        "rag/vector_store.py",
        "prompts/templates.py",
        "agents/crew.py",
        "agents/graph.py",
        "app.py"
    ]
    
    missing = 0
    for f in required_files:
        if os.path.exists(f):
            print(f"  [OK] {f} exists.")
        else:
            print(f"  [MISSING] {f} is MISSING.")
            missing += 1
            
    return missing

def main():
    print("=== AI Lab Assistant Setup Validator ===")
    missing_libs = check_imports()
    missing_files = check_files()
    
    print("\nSummary:")
    if missing_libs == 0 and missing_files == 0:
        print("Validation SUCCESSFUL! All dependencies and files are in place.")
        print("Run the application using: python app.py")
        sys.exit(0)
    else:
        print(f"Validation failed. Missing {missing_libs} packages and {missing_files} files.")
        print("Please check your setup.")
        sys.exit(1)

if __name__ == "__main__":
    main()
