"""
Test semplice del sistema chat
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.utils.ollama_client import get_ollama_client

def test_simple_chat():
    """Test molto semplice senza system prompt"""
    client = get_ollama_client()
    
    try:
        print("Testing simple generate_response...")
        response = client.generate_response(
            prompt="Ciao, chi sei?",
            system_prompt="",  # Empty system prompt
            max_tokens=50,
            temperature=0.7
        )
        
        if response:
            print(f"SUCCESS: {response}")
            return True
        else:
            print("FAILED: No response returned")
            return False
            
    except Exception as e:
        print(f"EXCEPTION: {e}")
        return False

if __name__ == "__main__":
    success = test_simple_chat()
    print("RESULT:", "SUCCESS" if success else "FAILED")