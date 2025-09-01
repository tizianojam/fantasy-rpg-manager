#!/usr/bin/env python3
"""
Simple debug script for Windows [Errno 22] error - no emoji, plain text only
"""

import requests
import json
import sys
import traceback

def test_simple_ollama():
    """Test simple Ollama generation"""
    print("Testing simple Ollama generation...")
    
    payload = {
        "model": "gemma2:9b-instruct-q4_K_M",
        "prompt": "Hello, how are you today?",
        "stream": False,
        "options": {
            "num_predict": 50,
            "temperature": 0.7
        }
    }
    
    try:
        print("  Method 1: Standard requests.post with json parameter...")
        response = requests.post(
            "http://localhost:11434/api/generate",
            json=payload,
            timeout=30
        )
        print(f"  Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"  Response: {result.get('response', 'No response')[:100]}")
        return True
    except Exception as e:
        print(f"  ERROR in Method 1: {e}")
        print(f"  Error type: {type(e)}")
        
    try:
        print("  Method 2: Manual encoding...")
        json_data = json.dumps(payload).encode('utf-8')
        response = requests.post(
            "http://localhost:11434/api/generate",
            data=json_data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        print(f"  Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"  Response: {result.get('response', 'No response')[:100]}")
        return True
    except Exception as e:
        print(f"  ERROR in Method 2: {e}")
        print(f"  Error type: {type(e)}")
        return False

def test_system_prompt():
    """Test with system prompt like NPCs use"""
    print("\nTesting with system prompt...")
    
    system_prompt = "You are a brave warrior named Gareth. Respond in character."
    user_message = "Hello, how are you?"
    full_prompt = f"{system_prompt}\n\nHuman: {user_message}\n\nAssistant:"
    
    payload = {
        "model": "gemma2:9b-instruct-q4_K_M",
        "prompt": full_prompt,
        "stream": False,
        "options": {
            "num_predict": 100,
            "temperature": 0.8
        }
    }
    
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json=payload,
            timeout=30
        )
        print(f"  Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"  Response: {result.get('response', 'No response')[:150]}")
        return True
    except Exception as e:
        print(f"  ERROR: {e}")
        print(f"  Error type: {type(e)}")
        traceback.print_exc()
        return False

def test_npc_direct():
    """Test our NPC client directly"""
    print("\nTesting NPC client directly...")
    
    try:
        # Add project path
        sys.path.insert(0, ".")
        from backend.utils.ollama_client import OllamaClient
        
        client = OllamaClient()
        
        print("  Testing server availability...")
        if not client.is_server_available():
            print("  ERROR: Server not available")
            return False
        
        print("  Server available, testing generation...")
        response = client.generate_response(
            prompt="Hello, tell me about yourself",
            system_prompt="You are a brave warrior named Gareth.",
            max_tokens=100,
            temperature=0.8
        )
        
        if response:
            print(f"  SUCCESS: {response[:150]}")
            return True
        else:
            print("  ERROR: No response generated")
            return False
            
    except Exception as e:
        print(f"  ERROR: {e}")
        print(f"  Error type: {type(e)}")
        traceback.print_exc()
        return False

def main():
    """Run debug tests"""
    print("Simple Windows Debug Script")
    print("=" * 40)
    
    # Test 1: Simple generation
    success1 = test_simple_ollama()
    
    # Test 2: System prompt
    success2 = test_system_prompt()
    
    # Test 3: Our NPC client
    success3 = test_npc_direct()
    
    print(f"\nResults:")
    print(f"  Simple generation: {'PASS' if success1 else 'FAIL'}")
    print(f"  System prompt: {'PASS' if success2 else 'FAIL'}")
    print(f"  NPC client: {'PASS' if success3 else 'FAIL'}")
    
    if not any([success1, success2, success3]):
        print("\nAll tests failed. The issue may be:")
        print("1. Ollama server not running or wrong model")
        print("2. Windows-specific HTTP/encoding issue") 
        print("3. Python environment issue")

if __name__ == "__main__":
    main()