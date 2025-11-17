import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from typing import List, Dict, Any

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
if not GROQ_API_KEY:
    raise RuntimeError(
        "GROQ_API_KEY is not set. Please add it to your .env file, e.g.\n"
        "GROQ_API_KEY=your_groq_api_key_here"
    )

llm = ChatGroq(
    model=GROQ_MODEL,
    groq_api_key=GROQ_API_KEY,
    temperature=0.2,
)

def _call_llm(system_prompt: str, user_prompt: str) -> str:
    messages: List[Dict[str, Any]] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    try:
        result = llm.invoke(messages)
        return getattr(result, "content", str(result))
    except Exception as e:
        # Retry once with a truncated user prompt if request too large
        text = str(e).lower()
        if "request too large" in text or "tokens per minute" in text or "413" in text:
            shortened = (user_prompt[: max(2000, len(user_prompt)//2) ]) + "\n\n...[truncated for retry]..."
            retry_messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": shortened},
            ]
            result = llm.invoke(retry_messages)
            return getattr(result, "content", str(result))
        raise


