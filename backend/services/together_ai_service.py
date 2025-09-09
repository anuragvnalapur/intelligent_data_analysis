# backend/services/together_ai_service.py
import requests
from ..config import settings

TOGETHER_URL = "https://api.together.ai/api/llm"  # Example placeholder — adjust to TogetherAI's actual endpoint
# NOTE: Together AI's exact endpoint/contract can vary. If your TogetherAI access uses a different base URL/format replace accordingly.

def together_query(prompt: str, model: str = "mistral-7b-instruct", max_tokens: int = 512, temperature: float = 0.0):
    """
    Send a prompt to TogetherAI and return a plain-text response.
    Adjust headers/payload if TogetherAI API differs.
    """
    if not settings.TOGETHER_API_KEY:
        return {"error": "TOGETHER_API_KEY not configured"}
    headers = {"Authorization": f"Bearer {settings.TOGETHER_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "input": prompt,
        "temperature": temperature,
        "max_tokens": max_tokens
    }
    try:
        r = requests.post(TOGETHER_URL, json=payload, headers=headers, timeout=30)
        r.raise_for_status()
        data = r.json()
        # Attempt to extract text response. Adjust if Together returns different shape.
        if isinstance(data, dict):
            # Common shapes: data["output"] or data["choices"][0]["text"]
            out = data.get("output") or (data.get("choices") and data["choices"][0].get("text"))
            if out:
                return {"text": out}
            # fallback
            return {"text": str(data)}
        return {"text": str(data)}
    except Exception as e:
        return {"error": str(e)}
