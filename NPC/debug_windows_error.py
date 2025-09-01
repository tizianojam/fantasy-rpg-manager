#!/usr/bin/env python3
"""
Debug script to isolate the Windows [Errno 22] Invalid argument error
"""

import requests
import json
import sys
import traceback

def test_basic_ollama():
    """Test basic Ollama connection"""
    print("Testing basic Ollama connection...")
    try:
        response = requests.get("http://localhost:11434/api/version", timeout=5)
        print(f"SUCCESS: Basic connection works: {response.status_code}")
        print(f"   Version: {response.json().get('version', 'unknown')}")
        return True
    except Exception as e:
        print(f"ERROR: Basic connection failed: {e}")
        return False

def test_simple_generate():
    """Test simple text generation without system prompt"""
    print("\n🤖 Testing simple text generation...")
    
    payload = {
        "model": "gemma2:9b-instruct-q4_K_M",
        "prompt": "Hello, how are you?",
        "stream": False,
        "options": {
            "num_predict": 50,
            "temperature": 0.7
        }
    }
    
    try:
        # Method 1: Using requests.post with json parameter
        print("   Method 1: Using json parameter...")
        response = requests.post(
            "http://localhost:11434/api/generate",
            json=payload,
            timeout=30
        )
        print(f"   ✅ Method 1 works: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"   Response: {result.get('response', '')[:50]}...")
        return True
    except Exception as e:
        print(f"   ❌ Method 1 failed: {e}")
        print(f"   Error type: {type(e)}")
        traceback.print_exc()
        
    try:
        # Method 2: Using data parameter with explicit encoding
        print("   Method 2: Using data parameter with UTF-8 encoding...")
        json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        response = requests.post(
            "http://localhost:11434/api/generate",
            data=json_data,
            headers={
                "Content-Type": "application/json; charset=utf-8",
                "Accept": "application/json"
            },
            timeout=30
        )
        print(f"   ✅ Method 2 works: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"   Response: {result.get('response', '')[:50]}...")
        return True
    except Exception as e:
        print(f"   ❌ Method 2 failed: {e}")
        print(f"   Error type: {type(e)}")
        traceback.print_exc()
        
    return False

def test_with_system_prompt():
    """Test with system prompt (like NPCs use)"""
    print("\n📝 Testing with system prompt...")
    
    system_prompt = "Sei un guerriero coraggioso di nome Gareth. Rispondi in carattere."
    user_message = "Ciao, come stai?"
    full_prompt = f"{system_prompt}\n\nHuman: {user_message}\n\nAssistant:"
    
    payload = {
        "model": "gemma2:9b-instruct-q4_K_M", 
        "prompt": full_prompt,
        "stream": False,
        "options": {
            "num_predict": 100,
            "temperature": 0.8,
            "stop": ["Human:", "User:"]
        }
    }
    
    try:
        print("   Testing system prompt with clean encoding...")
        
        # Clean the prompt like we do in the code
        clean_prompt = full_prompt.encode('utf-8', errors='ignore').decode('utf-8')
        payload["prompt"] = clean_prompt
        
        json_data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        response = requests.post(
            "http://localhost:11434/api/generate",
            data=json_data,
            headers={
                "Content-Type": "application/json; charset=utf-8",
                "Accept": "application/json"
            },
            timeout=30
        )
        print(f"   ✅ System prompt test works: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"   Response: {result.get('response', '')[:100]}...")
        return True
    except Exception as e:
        print(f"   ❌ System prompt test failed: {e}")
        print(f"   Error type: {type(e)}")
        traceback.print_exc()
        return False

def test_npc_integration():
    """Test the actual NPC integration path"""
    print("\n🎭 Testing NPC integration path...")
    
    try:
        # Import our classes
        sys.path.insert(0, ".")
        from backend.utils.ollama_client import get_ollama_client
        from backend.models.npc import NPC
        
        # Create or load an NPC
        print("   Loading NPC...")
        npc = NPC.load_by_id(1)
        if not npc:
            print("   No NPC found with ID 1, trying to create one...")
            # This would require database setup, skip for now
            print("   ⚠️ Skipping NPC creation - database not set up")
            return False
        
        print(f"   Found NPC: {npc.nome}")
        
        # Test Ollama client
        print("   Testing Ollama client...")
        client = get_ollama_client()
        
        if not client.is_server_available():
            print("   ❌ Ollama server not available")
            return False
        
        response = client.chat_with_npc(
            npc_system_prompt=npc.model.system_prompt,
            user_message="Ciao, dimmi qualcosa di te."
        )
        
        if response:
            print(f"   ✅ NPC integration works!")
            print(f"   Response: {response[:100]}...")
            return True
        else:
            print("   ❌ NPC integration failed - no response")
            return False
            
    except Exception as e:
        print(f"   ❌ NPC integration failed: {e}")
        print(f"   Error type: {type(e)}")
        traceback.print_exc()
        return False

def main():
    """Run all debug tests"""
    print("DEBUG: Windows [Errno 22] Debug Script")
    print("=" * 50)
    
    print(f"Python version: {sys.version}")
    print(f"Platform: {sys.platform}")
    print()
    
    # Test basic connection
    if not test_basic_ollama():
        print("❌ Basic Ollama connection failed - check if Ollama is running")
        return
    
    # Test simple generation
    if not test_simple_generate():
        print("❌ Simple text generation failed")
        return
    
    # Test with system prompt
    if not test_with_system_prompt():
        print("❌ System prompt test failed")
        return
    
    # Test NPC integration
    if not test_npc_integration():
        print("⚠️ NPC integration test failed or skipped")
    
    print("\n✅ Debug tests completed!")
    print("If you're still getting [Errno 22], the issue may be in the web server layer.")

if __name__ == "__main__":
    main()