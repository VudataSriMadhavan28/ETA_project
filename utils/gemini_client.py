import os
from google import genai

def generate_text(prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    if not api_key or api_key == "PASTE_YOUR_API_KEY_HERE":
        raise ValueError("Gemini API key is missing. Add GEMINI_API_KEY to your .env file.")
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(model=model, contents=prompt)
    text = getattr(response, "text", None)
    if not text:
        raise RuntimeError("Gemini returned an empty response. Try again or use a different model.")
    return text
