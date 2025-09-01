"""
Test con system prompt NPC
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.models.npc import NPC
from backend.utils.ollama_client import get_ollama_client

def test_npc_chat():
    """Test con system prompt NPC reale"""
    
    # Load NPC
    npc = NPC.load_by_id(17)  # Pietro il Seminatore
    if not npc:
        print("ERROR: Could not load NPC")
        return False
    
    print(f"Testing with NPC: {npc.model.nome}")
    print(f"System prompt length: {len(npc.model.system_prompt)}")
    
    # Check for non-ASCII
    has_non_ascii = any(ord(c) > 127 for c in npc.model.system_prompt)
    print(f"Contains non-ASCII: {has_non_ascii}")
    
    if has_non_ascii:
        print("ERROR: System prompt still contains non-ASCII characters!")
        return False
    
    client = get_ollama_client()
    
    try:
        print("Testing with NPC system prompt...")
        response = client.chat_with_npc(
            npc_system_prompt=npc.model.system_prompt,
            user_message="Ciao, chi sei?"
        )
        
        if response:
            print(f"SUCCESS: {response[:100]}...")
            return True
        else:
            print("FAILED: No response returned")
            return False
            
    except Exception as e:
        print(f"EXCEPTION: {e}")
        return False

if __name__ == "__main__":
    success = test_npc_chat()
    print("RESULT:", "SUCCESS" if success else "FAILED")