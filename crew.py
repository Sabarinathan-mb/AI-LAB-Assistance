from crewai import Agent, Task, Crew, Process
from utils.config import Config
from prompts.templates import (
    LAB_EXPERT_PROMPT,
    CODING_ASSISTANT_PROMPT,
    VIVA_COACH_PROMPT,
    RECORD_WRITER_PROMPT
)

def get_crew_agent(agent_type: str, llm):
    """Factory to create the requested CrewAI Agent."""
    if agent_type == "lab_expert":
        return Agent(
            role="Lab Expert",
            goal="Answer laboratory questions strictly from the provided manual context.",
            backstory="You are a seasoned engineering laboratory instructor who helps students understand lab experiments strictly using provided manuals.",
            verbose=True,
            llm=llm,
            allow_delegation=False
        )
    elif agent_type == "coding_assistant":
        return Agent(
            role="Coding Assistant",
            goal="Explain code line-by-line, detect bugs, suggest fixes, and generate input/output samples.",
            backstory="You are an expert programming lab assistant proficient in Python, C, C++, and Java who explains concepts clearly.",
            verbose=True,
            llm=llm,
            allow_delegation=False
        )
    elif agent_type == "viva_coach":
        return Agent(
            role="Viva Coach",
            goal="Generate challenging viva questions, answers, and multiple-choice questions (MCQs) for lab preparation.",
            backstory="You are an experienced external examiner known for asking conceptual and troubleshooting questions during practical exams.",
            verbose=True,
            llm=llm,
            allow_delegation=False
        )
    elif agent_type == "record_writer":
        return Agent(
            role="Record Writer",
            goal="Generate clean, well-formatted, and detailed laboratory records.",
            backstory="You are an academic records expert who writes structural reports including Aim, Theory, Procedure, Code, Output, and Results.",
            verbose=True,
            llm=llm,
            allow_delegation=False
        )
    else:
        raise ValueError(f"Unknown agent type: {agent_type}")

def run_agent_task(agent_type: str, query: str, context: str = "") -> str:
    """
    Initializes a CrewAI Agent and Task based on the type,
    executes the crew, and returns the result.
    """
    llm = Config.get_llm()
    agent = get_crew_agent(agent_type, llm)
    
    # Define tasks with their respective templates
    if agent_type == "lab_expert":
        description = LAB_EXPERT_PROMPT.format(query=query, context=context)
        expected_output = "A detailed answer referencing the document context and citing the source manual filename."
    elif agent_type == "coding_assistant":
        description = CODING_ASSISTANT_PROMPT.format(query=query)
        expected_output = "An explanation, bug fixes, sample input/output, and a clean markdown code block."
    elif agent_type == "viva_coach":
        description = VIVA_COACH_PROMPT.format(query=query, context=context)
        expected_output = "A list of generated viva questions with answers or MCQs with explanations."
    elif agent_type == "record_writer":
        description = RECORD_WRITER_PROMPT.format(query=query)
        expected_output = "A complete structured lab record including Aim, Theory, Algorithm, Procedure, Code, Output, Result, and Viva questions."
    else:
        raise ValueError(f"Unknown agent type: {agent_type}")

    task = Task(
        description=description,
        expected_output=expected_output,
        agent=agent
    )
    
    crew = Crew(
        agents=[agent],
        tasks=[task],
        process=Process.sequential,
        verbose=True
    )
    
    # Execute
    result = crew.kickoff()
    
    # Convert CrewOutput to string
    return str(result)
