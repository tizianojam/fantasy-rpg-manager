"""
Test diretto di Ollama senza system prompt
"""

import requests
import json

def test_ollama():
    url = "http://localhost:11434/api/generate"
    
    # Test molto semplice
    payload = {
        "model": "gemma2:9b-instruct-q4_K_M",
        "prompt": "Ciao, chi sei?",
        "stream": False,
        "options": {
            "num_predict": 50,
            "temperature": 0.7
        }
    }
    
    try:
        print("Testing simple request...")
        json_data = json.dumps(payload, ensure_ascii=True)
        print(f"JSON payload: {json_data}")
        
        response = requests.post(
            url,
            data=json_data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Response: {result.get('response', 'No response')}")
            return True
        else:
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"Exception: {e}")
        return False

if __name__ == "__main__":
    success = test_ollama()
    if success:
        print("✅ Ollama works directly")
    else:
        print("❌ Ollama test failed")