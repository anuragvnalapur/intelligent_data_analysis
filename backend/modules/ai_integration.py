# backend/modules/ai_integration.py
import os
import requests
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
HF_KEY = os.getenv("HF_API_KEY")
OPENAI_URL = "https://api.openai.com/v1/chat/completions"
HF_INFERENCE_URL = "https://api-inference.huggingface.co/models/facebook/bart-large-mnli"  # sample

def parse_intent(user_query: str, df_sample: str = None) -> dict:
    # Minimal intent parsing using OpenAI (replace with HF if you prefer)
    if OPENAI_KEY:
        headers = {"Authorization": f"Bearer {OPENAI_KEY}"}
        prompt = f"""You are a data assistant. Given a user request: "{user_query}", and a CSV sample:
{df_sample}
Return a JSON with keys: action, params.
Examples:
"user: show mean sales by region" -> {"'action'": "'aggregate'", "'params'": {"'by'":"'region'","'column'":"'sales'","'agg'":"'mean'"}}.
Now respond only with JSON."""
        data = {
            "model": "gpt-3.5-turbo",
            "messages": [{"role":"user", "content": prompt}],
            "temperature": 0,
            "max_tokens": 300
        }
        r = requests.post(OPENAI_URL, headers=headers, json=data, timeout=15)
        if r.ok:
            try:
                txt = r.json()["choices"][0]["message"]["content"]
                # try parse JSON safely
                import json
                return json.loads(txt)
            except Exception:
                return {"action": "describe", "params": {}}
    # fallback heuristic
    q = user_query.lower()
    if "mean" in q or "average" in q:
        return {"action": "aggregate", "params": {}}
    if "plot" in q or "graph" in q:
        return {"action": "plot", "params": {}}
    return {"action": "describe", "params": {}}

def huggingface_text_summarize(text: str):
    if not HF_KEY:
        return {"error": "HF key not set"}
    headers = {"Authorization": f"Bearer {HF_KEY}"}
    data = {"inputs": text}
    r = requests.post(HF_INFERENCE_URL, headers=headers, json=data, timeout=20)
    if r.ok:
        return r.json()
    return {"error": r.text}
