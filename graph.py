from typing import List, Dict, Any, TypedDict
from langgraph.graph import StateGraph, END

from utils.config import Config
from prompts.templates import ROUTER_PROMPT
from rag.vector_store import retrieve_context
from agents.crew import run_agent_task

# State Definition
class AgentState(TypedDict):
    query: str
    context: str
    citations: List[Dict[str, Any]]
    selected_agent: str
    response: str

def router_node(state: AgentState) -> Dict[str, Any]:
    """
    Classifies the user query into one of the specialized agents.
    """
    query = state["query"]
    llm = Config.get_llm()
    
    prompt = ROUTER_PROMPT.format(query=query)
    
    try:
        response = llm.invoke(prompt)
        if hasattr(response, 'content'):
            agent_choice = response.content.strip().lower()
        else:
            agent_choice = str(response).strip().lower()
    except Exception as e:
        print(f"Routing failed: {e}. Defaulting to 'lab_expert'.")
        agent_choice = "lab_expert"
        
    # Validation
    valid_agents = ["lab_expert", "coding_assistant", "viva_coach", "record_writer"]
    
    # Simple contains/cleanup checks in case LLM outputs extra words
    matched_agent = "lab_expert"
    for agent in valid_agents:
        if agent in agent_choice:
            matched_agent = agent
            break
            
    print(f"[Router Agent] Decision: {matched_agent}")
    return {"selected_agent": matched_agent}

def lab_expert_node(state: AgentState) -> Dict[str, Any]:
    """
    Lab Expert Node: retrieves context from vectorstore and answers user questions.
    """
    query = state["query"]
    context, citations = retrieve_context(query)
    
    print(f"[Lab Expert Node] Processing query with {len(citations)} retrieved source chunks.")
    response = run_agent_task("lab_expert", query, context=context)
    
    return {
        "context": context,
        "citations": citations,
        "response": response
    }

def coding_assistant_node(state: AgentState) -> Dict[str, Any]:
    """
    Coding Assistant Node: answers coding, debugging, or test case questions.
    """
    query = state["query"]
    print("[Coding Assistant Node] Processing query.")
    response = run_agent_task("coding_assistant", query)
    
    return {
        "response": response,
        "context": "",
        "citations": []
    }

def viva_coach_node(state: AgentState) -> Dict[str, Any]:
    """
    Viva Coach Node: generates viva questions, MCQs, or answers viva doubts.
    """
    query = state["query"]
    # Retrieve context in case they are asking viva questions about uploaded manual
    context, citations = retrieve_context(query)
    
    print(f"[Viva Coach Node] Processing query with {len(citations)} context chunks.")
    response = run_agent_task("viva_coach", query, context=context)
    
    return {
        "context": context,
        "citations": citations,
        "response": response
    }

def record_writer_node(state: AgentState) -> Dict[str, Any]:
    """
    Record Writer Node: generates formatted lab records.
    """
    query = state["query"]
    print("[Record Writer Node] Processing query.")
    response = run_agent_task("record_writer", query)
    
    return {
        "response": response,
        "context": "",
        "citations": []
    }

# Build LangGraph Workflow
workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("router", router_node)
workflow.add_node("lab_expert", lab_expert_node)
workflow.add_node("coding_assistant", coding_assistant_node)
workflow.add_node("viva_coach", viva_coach_node)
workflow.add_node("record_writer", record_writer_node)

# Set Entry Point
workflow.set_entry_point("router")

# Define Routing Edges
def route_decision(state: AgentState) -> str:
    return state["selected_agent"]

workflow.add_conditional_edges(
    "router",
    route_decision,
    {
        "lab_expert": "lab_expert",
        "coding_assistant": "coding_assistant",
        "viva_coach": "viva_coach",
        "record_writer": "record_writer"
    }
)

# Connect nodes to End
workflow.add_edge("lab_expert", END)
workflow.add_edge("coding_assistant", END)
workflow.add_edge("viva_coach", END)
workflow.add_edge("record_writer", END)

# Compile Graph
graph = workflow.compile()

def process_user_query(query: str) -> Dict[str, Any]:
    """
    Runner helper to feed the initial state into the graph and retrieve the final state.
    """
    initial_state = {
        "query": query,
        "context": "",
        "citations": [],
        "selected_agent": "",
        "response": ""
    }
    
    try:
        final_state = graph.invoke(initial_state)
        return final_state
    except Exception as e:
        print(f"Error executing LangGraph: {e}")
        return {
            "query": query,
            "context": "",
            "citations": [],
            "selected_agent": "error",
            "response": f"An error occurred while processing your request: {e}"
        }
