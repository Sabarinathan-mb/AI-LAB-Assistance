import os
import shutil
import gradio as gr

from utils.config import Config
from rag.vector_store import build_vector_store, DATA_DIR, DB_FAISS_DIR
from agents.graph import process_user_query

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)

# Custom CSS for premium Glassmorphism and dark mode aesthetics
CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

body, .gradio-container {
    font-family: 'Outfit', sans-serif !important;
    background-color: #0b0c10 !important;
    color: #c5c6c7 !important;
}

/* Glassmorphic boxes */
.glass-panel {
    background: rgba(31, 41, 55, 0.4) !important;
    backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 16px !important;
    padding: 20px !important;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37) !important;
}

.sidebar-panel {
    background: rgba(17, 24, 39, 0.6) !important;
    backdrop-filter: blur(12px) !important;
    border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
    padding: 15px !important;
}

/* Premium Gradient Header */
.main-header {
    text-align: center;
    margin-bottom: 30px;
    padding: 20px 0;
}

.main-header h1 {
    font-size: 2.8rem;
    font-weight: 700;
    background: linear-gradient(135deg, #64ffda 0%, #4facfe 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 5px;
}

.main-header p {
    color: #8892b0;
    font-size: 1.1rem;
}

/* Standard Buttons and gradients */
.btn-primary {
    background: linear-gradient(135deg, #1f4068 0%, #162447 100%) !important;
    border: 1px solid #1f4068 !important;
    color: #64ffda !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 15px rgba(31, 64, 104, 0.4) !important;
    transition: all 0.3s ease !important;
}

.btn-primary:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(100, 255, 218, 0.3) !important;
    background: linear-gradient(135deg, #162447 0%, #1f4068 100%) !important;
}

.btn-accent {
    background: linear-gradient(135deg, #64ffda 0%, #00b0ff 100%) !important;
    border: none !important;
    color: #0b0c10 !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 15px rgba(100, 255, 218, 0.3) !important;
    transition: all 0.3s ease !important;
}

.btn-accent:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(100, 255, 218, 0.5) !important;
}

/* Chatbot bubbles customization */
.chatbot .user {
    background-color: #1f4068 !important;
    color: #ffffff !important;
    border-radius: 12px 12px 0px 12px !important;
}

.chatbot .bot {
    background-color: #1a1a24 !important;
    color: #e2e8f0 !important;
    border: 1px solid rgba(255, 255, 255, 0.05) !important;
    border-radius: 12px 12px 12px 0px !important;
}

/* Form styling */
input, textarea, select {
    background-color: #1a1a24 !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    color: #e2e8f0 !important;
    border-radius: 8px !important;
}

input:focus, textarea:focus {
    border-color: #64ffda !important;
}

/* Hide retry, undo, and clear buttons in Gradio 5/6 ChatInterface */
button[aria-label='Retry'], 
button[aria-label='Undo'], 
button[aria-label='Clear'] { 
    display: none !important; 
}
"""

def get_existing_manuals():
    """Returns a list of filenames of currently uploaded lab manuals."""
    if not os.path.exists(DATA_DIR):
        return []
    return [f for f in os.listdir(DATA_DIR) if os.path.isfile(os.path.join(DATA_DIR, f))]

def get_existing_manuals_markdown():
    """Formats the manual names as a bulleted markdown string."""
    manuals = get_existing_manuals()
    if not manuals:
        return "⚠️ *No lab manuals uploaded yet.*"
    return "\n".join([f"📄 `{m}`" for m in manuals])

def handle_file_upload(file_list):
    """Saves files locally and updates the FAISS vector store index."""
    if not file_list:
        return "No files were uploaded.", get_existing_manuals_markdown()
    
    saved_paths = []
    # Support both list of files or single file
    if not isinstance(file_list, list):
        file_list = [file_list]
        
    for f in file_list:
        filename = os.path.basename(f.name)
        dest_path = os.path.join(DATA_DIR, filename)
        # Copy temporary file to workspace data folder
        shutil.copy(f.name, dest_path)
        saved_paths.append(dest_path)
        
    success = build_vector_store(saved_paths)
    
    if success:
        msg = f"✅ Indexed {len(saved_paths)} manual(s) successfully!"
    else:
        msg = "❌ Error processing or indexing the uploaded manual(s)."
        
    return msg, get_existing_manuals_markdown()

def clear_all_manuals():
    """Deletes uploaded manuals and clears the vector store."""
    try:
        if os.path.exists(DATA_DIR):
            shutil.rmtree(DATA_DIR)
            os.makedirs(DATA_DIR, exist_ok=True)
            
        if os.path.exists(DB_FAISS_DIR):
            shutil.rmtree(DB_FAISS_DIR)
            
        return "🧹 Cleared all manuals and vector store.", get_existing_manuals_markdown()
    except Exception as e:
        return f"❌ Error clearing manuals: {e}", get_existing_manuals_markdown()

# Tab 1: Chatbot Routing Function
def chat_fn(message, history):
    # Execute LangGraph workflow
    state = process_user_query(message)
    
    # Extract router classification
    agent_name = state.get("selected_agent", "lab_expert").replace("_", " ").title()
    agent_tag = f"🤖 **[Routed to: {agent_name} Agent]**\n\n"
    
    # Get response and append citations if context was used
    response = state.get("response", "No response generated.")
    final_reply = agent_tag + response
    
    citations = state.get("citations", [])
    if citations:
        citation_text = "\n\n📚 **Source Citations:**\n"
        seen_citations = set()
        for cit in citations:
            source_key = (cit["filename"], cit["snippet"][:50])
            if source_key not in seen_citations:
                seen_citations.add(source_key)
                citation_text += f"- **{cit['filename']}**: *\"{cit['snippet']}\"*\n"
        final_reply += citation_text
        
    return final_reply

# Tab 2: Coding Assistant Function
def run_coding_helper(language, code, task_type, custom_query=""):
    if not code.strip():
        return "⚠️ Please paste your code first."
        
    if task_type == "Explain Code Line-by-Line":
        query = f"Explain this {language} code line-by-line:\n\n```\n{code}\n```"
    elif task_type == "Detect & Fix Bugs":
        query = f"Detect bugs in this {language} code, explain the fixes, and provide the corrected code:\n\n```\n{code}\n```"
    elif task_type == "Generate Test Cases":
        query = f"Generate sample inputs and expected outputs (test cases) for this {language} code:\n\n```\n{code}\n```"
    else: # Custom Query
        if not custom_query.strip():
            return "⚠️ Please provide a custom coding question."
        query = f"Answer this question about the code: {custom_query}\n\nCode:\n```\n{code}\n```"
        
    state = process_user_query(query)
    return state.get("response", "No response generated.")

# Tab 3: Viva Coach Function
def run_viva_helper(action, custom_query=""):
    if action == "Generate 5 Viva Q&A":
        query = "Generate 5 challenging viva/oral exam questions with detailed answers based on the uploaded manual."
    elif action == "Generate 5 MCQs":
        query = "Generate 5 multiple choice questions (MCQs) with options A-D, answers, and explanations based on the uploaded manual."
    else: # Custom question
        if not custom_query.strip():
            return "⚠️ Please enter your question or doubt."
        query = f"Answer this viva preparation query: {custom_query}"
        
    state = process_user_query(query)
    return state.get("response", "No response generated.")

# Tab 4: Record Writer Function
def run_record_helper(experiment_aim, theory_guidelines):
    if not experiment_aim.strip():
        return "⚠️ Please provide the Aim/Name of the experiment."
        
    query = f"Generate a complete lab record for: {experiment_aim}."
    if theory_guidelines.strip():
        query += f" Include the following details/guidelines: {theory_guidelines}"
        
    state = process_user_query(query)
    return state.get("response", "No response generated.")

# Build Gradio UI
with gr.Blocks(title="AI Lab Assistant") as demo:
    
    # Title Header
    gr.HTML(
        """
        <div class="main-header">
            <h1>🧪 AI Lab Assistant</h1>
            <p>Your intelligent companion for engineering laboratory classes, coding, viva preparation, and record writing</p>
        </div>
        """
    )
    
    with gr.Row():
        
        # Sidebar for manual uploads & config details
        with gr.Column(scale=1, elem_classes="sidebar-panel glass-panel"):
            gr.Markdown("### 🗂️ Lab Manual Documents")
            
            file_uploader = gr.File(
                label="Upload Lab Manual (PDF, DOCX, TXT)",
                file_types=[".pdf", ".docx", ".txt"],
                file_count="multiple",
                elem_id="uploader"
            )
            
            upload_btn = gr.Button("📤 Upload & Index Chunks", elem_classes="btn-primary")
            upload_status = gr.Markdown("")
            
            gr.Markdown("---")
            gr.Markdown("### 📋 Indexed Documents")
            indexed_manuals_list = gr.Markdown(get_existing_manuals_markdown())
            
            clear_btn = gr.Button("🧹 Clear All Documents", elem_classes="btn-primary")
            
            gr.Markdown("---")
            gr.Markdown("### ⚙️ System Environment")
            gr.Markdown(
                f"""
                - **Selected LLM Provider**: `{Config.LLM_PROVIDER.upper()}`
                - **Ollama Model**: `{Config.OLLAMA_MODEL}`
                - **Groq Model**: `{Config.GROQ_MODEL}`
                - **Embeddings**: `Local HuggingFace MiniLM`
                - **Device**: `{Config.DEVICE.upper()}`
                """
            )
            
        # Main Interface Columns
        with gr.Column(scale=3):
            with gr.Tabs():
                
                # Tab 1: RAG Chat
                with gr.Tab("💬 Interactive Lab Chat"):
                    gr.Markdown("Ask anything about your experiments, lab setup, or theoretical concepts.")
                    gr.ChatInterface(
                        chat_fn,
                        chatbot=gr.Chatbot(height=500, elem_classes="chatbot"),
                        textbox=gr.Textbox(placeholder="What is the aim of experiment 3?", container=False, scale=7),
                        submit_btn=gr.Button("Submit", variant="primary", scale=1, elem_classes="btn-accent"),
                    )
                    
                # Tab 2: Coding Assistant
                with gr.Tab("💻 Coding Assistant"):
                    gr.Markdown("Get help with explaining, debugging, or writing test inputs for your lab codes.")
                    with gr.Row():
                        with gr.Column(scale=2):
                            code_input = gr.Textbox(
                                label="Paste Code Here",
                                placeholder="Paste your C/C++/Java/Python code...",
                                lines=15,
                                max_lines=25
                            )
                        with gr.Column(scale=1):
                            lang_selector = gr.Dropdown(
                                choices=["Python", "C", "C++", "Java"],
                                value="Python",
                                label="Language"
                            )
                            coding_task = gr.Radio(
                                choices=[
                                    "Explain Code Line-by-Line",
                                    "Detect & Fix Bugs",
                                    "Generate Test Cases",
                                    "Custom Query"
                                ],
                                value="Explain Code Line-by-Line",
                                label="Coding Action"
                            )
                            custom_coding_input = gr.Textbox(
                                label="Custom Query (Optional)",
                                placeholder="Explain the recursive function in this code..."
                            )
                            submit_code_btn = gr.Button("🚀 Process Code", elem_classes="btn-accent")
                            
                    code_output = gr.Markdown(
                        value="### Coding Assistant Output\n*Code analysis results will appear here in formatted markdown...*",
                        elem_classes="glass-panel"
                    )
                    
                # Tab 3: Viva Prep
                with gr.Tab("🎓 Viva Preparation"):
                    gr.Markdown("Test your knowledge and prepare for practical exams with questions generated from your lab documents.")
                    with gr.Row():
                        with gr.Column(scale=1):
                            viva_task = gr.Radio(
                                choices=[
                                    "Generate 5 Viva Q&A",
                                    "Generate 5 MCQs",
                                    "Ask Custom Viva Question"
                                ],
                                value="Generate 5 Viva Q&A",
                                label="Viva Action"
                            )
                            custom_viva_input = gr.Textbox(
                                label="Custom Question/Topic",
                                placeholder="What is the time complexity of bubble sort?"
                            )
                            submit_viva_btn = gr.Button("🧠 Get Questions / Answers", elem_classes="btn-accent")
                            
                        with gr.Column(scale=2):
                            viva_output = gr.Markdown(
                                value="### Viva Preparation Assistant\n*Viva questions and study materials will appear here...*",
                                elem_classes="glass-panel"
                            )
                            
                # Tab 4: Lab Record Generator
                with gr.Tab("📝 Lab Record Generator"):
                    gr.Markdown("Automatically generate structured reports for your laboratory record notebooks.")
                    with gr.Row():
                        with gr.Column(scale=1):
                            exp_aim = gr.Textbox(
                                label="Experiment Aim / Title",
                                placeholder="E.g., Design a C++ class to implement a stack using arrays.",
                                lines=3
                            )
                            theory_details = gr.Textbox(
                                label="Additional Guidelines / Theory Details (Optional)",
                                placeholder="E.g., Include push, pop, and peak operations. Explain time complexity.",
                                lines=4
                            )
                            submit_record_btn = gr.Button("📝 Generate Lab Record", elem_classes="btn-accent")
                            
                        with gr.Column(scale=2):
                            record_output = gr.Markdown(
                                value="### Generated Lab Record Output\n*Copyable structured lab record will be displayed here...*",
                                elem_classes="glass-panel"
                            )
                            
    # Wire button functions
    upload_btn.click(
        fn=handle_file_upload,
        inputs=[file_uploader],
        outputs=[upload_status, indexed_manuals_list]
    )
    
    clear_btn.click(
        fn=clear_all_manuals,
        outputs=[upload_status, indexed_manuals_list]
    )
    
    submit_code_btn.click(
        fn=run_coding_helper,
        inputs=[lang_selector, code_input, coding_task, custom_coding_input],
        outputs=[code_output]
    )
    
    submit_viva_btn.click(
        fn=run_viva_helper,
        inputs=[viva_task, custom_viva_input],
        outputs=[viva_output]
    )
    
    submit_record_btn.click(
        fn=run_record_helper,
        inputs=[exp_aim, theory_details],
        outputs=[record_output]
    )

if __name__ == "__main__":
    # Launch app locally with custom CSS injected for Gradio 6
    demo.launch(server_name="127.0.0.1", server_port=7860, share=False, css=CUSTOM_CSS)
