"""
Simple Ollama client for Windows - no sessions, no complex encoding
"""

import requests
import json

def simple_ollama_request(prompt, model="gemma2:9b-instruct-q4_K_M"):
    """Simple Ollama request without sessions or complex handling"""
    
    url = "http://localhost:11434/api/generate"
    
    # Ensure prompt is simple ASCII
    clean_prompt = ''.join(c for c in prompt if ord(c) < 128)
    
    payload = {
        "model": model,
        "prompt": clean_prompt,
        "stream": False,
        "options": {
            "num_predict": 300,
            "temperature": 0.8
        }
    }
    
    try:
        # Simple direct request
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        return result.get("response", "").strip()
        
    except Exception as e:
        print(f"Simple Ollama error: {e}")
        return None