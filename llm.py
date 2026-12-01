import requests

def ask_llm(prompt):
    res = requests.post("http://localhost:11434/api/generate", json={
        "model": "qwen2.5:3b",
        "prompt": prompt,
        "stream": False
    })
    return res.json()["response"]