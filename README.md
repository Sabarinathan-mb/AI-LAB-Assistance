# 🧪 AI Lab Assistant

An intelligent multi-agent desktop application designed to assist engineering students and instructors with laboratory manual reading (RAG), line-by-line code explanations, bug detection, viva preparation (MCQs & Q&A), and record generation.

Built with **Python**, **Gradio**, **FAISS**, **LangChain**, **LangGraph**, and **CrewAI**, and powered by local models like **Gemma 2B** / **Llama 3** (via Ollama) or cloud inference (via Groq/OpenAI).

---

## ✨ Features

1. **💬 RAG-Powered Lab Manual Chat**:
   - Upload PDF, DOCX, or TXT lab manuals.
   - Automatically parses, chunks, embeds (using local HuggingFace Embeddings), and index documents in a FAISS vector database.
   - Answers questions strictly using retrieved text and displays citations detailing the source manual filename.

2. **💻 Coding Assistant**:
   - Understand and write lab program codes in **Python, C, C++, and Java**.
   - Explain execution logic line-by-line.
   - Detect syntax or logical bugs and provide formatted fixes.
   - Generate sample test cases (input/output parameters).

3. **🎓 Viva Preparation**:
   - Generate challenging oral/viva questions with answers based on the uploaded manual context.
   - Generate Multiple Choice Questions (MCQs) with options A-D, answers, and educational explanations.
   - Answer custom viva prep doubts.

4. **📝 Lab Record Writer**:
   - Generate complete laboratory records: Aim, Theory, Algorithm, Procedure, Code, Output, Results, and related viva questions.
   - High-quality formatted output, ready for printing or writing.

5. **🤖 LangGraph & CrewAI Routing Orchestration**:
   - A **Router Agent** automatically determines user intent.
   - LangGraph redirects execution to the specific specialized agent: **Lab Expert**, **Coding Assistant**, **Viva Coach**, or **Record Writer**.
   - Each agent is implemented as a specialized CrewAI Agent with tailored goals and backstories.

---

## 📂 Project Structure

```
project/
├── app.py                  # Gradio UI & app entry point
├── requirements.txt        # Python package dependencies
├── README.md               # Project documentation and setup guide
├── .env                    # System configuration variables (Git ignored)
├── .env.example            # Environment variables template
├── agents/
│   ├── __init__.py
│   ├── crew.py             # CrewAI Agents and Tasks definitions
│   └── graph.py            # LangGraph Workflow and Router definitions
├── rag/
│   ├── __init__.py
│   ├── document_loader.py  # PDF, DOCX, TXT loaders
│   └── vector_store.py     # FAISS setup, chunking, embedding, retrieval
├── prompts/
│   ├── __init__.py
│   └── templates.py        # Prompts for different tasks
├── utils/
│   ├── __init__.py
│   └── config.py           # Configuration manager (.env loader, LLM initializers)
├── data/                   # Raw documents folder (created on file upload)
└── vectorstore/            # FAISS index storage folder (created on indexing)
```

---

## 🛠️ Installation & Setup

### 1. Prerequisites
- Python 3.9, 3.10, or 3.11 installed.
- (Recommended) [Ollama](https://ollama.com/) installed on your machine to run models locally.

### 2. Clone the Repository
Open a terminal in the folder containing these files.

### 3. Install Dependencies
Create a python virtual environment and install dependencies:
```bash
# Create a virtual environment
python -m venv venv

# Activate it (Windows)
.\venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
copy .env.example .env
```
Open `.env` in a text editor and customize the parameters:
- **For local execution (Ollama)**: Keep `LLM_PROVIDER=ollama`. Install Ollama and pull your preferred model:
  ```bash
  ollama run gemma2b
  # or llama3
  ```
- **For cloud execution (Groq - highly recommended for speed & quality)**: Set `LLM_PROVIDER=groq` and supply a `GROQ_API_KEY` from [console.groq.com](https://console.groq.com/).
- **For OpenAI**: Set `LLM_PROVIDER=openai` and supply your `OPENAI_API_KEY`.

---

## 🚀 How to Run the App

1. Make sure your virtual environment is active.
2. Run the application:
   ```bash
   python app.py
   ```
3. Open the local link displayed in the terminal:
   `http://127.0.0.1:7860`

---

## 💡 How to Use the App

1. **Upload Lab Documents**: Use the sidebar file uploader. Drag and drop your lab syllabus, lab manual PDF, or txt instructions, then click **Upload & Index Chunks**. Once indexed, they will appear in the **Indexed Documents** list.
2. **Interactive Lab Chat**: Ask queries like *"Describe the circuit parameters of Experiment 2"* or *"Explain the theory behind Dijkstra's algorithm from our manual"*. Notice the system displays the routed agent and citation list.
3. **Coding Assistant**: Paste code, select your language, choose an action (e.g. *Detect & Fix Bugs*), and hit **Process Code**.
4. **Viva Prep**: Use the Viva tab to generate MCQs or Q&As automatically from the manual to prepare for your exam.
5. **Record Generator**: Input the experiment's Aim, click **Generate Lab Record**, and copy-paste the formatted markdown output directly into your word processor.
