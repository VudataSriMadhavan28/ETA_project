from agents.summary_agent import build_prompt

def transform_content(source_text, task, length="Balanced", audience="Clear and simple", question=""):
    """Route the request to a task-specific prompt and call Gemini."""
    from utils.gemini_client import generate_text
    prompt = build_prompt(source_text, task, length, audience, question)
    return generate_text(prompt)
