"""
Test del warmup direttamente
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from backend.utils.chat_handler import get_chat_handler

def test_warmup():
    """Test diretto del warmup"""
    
    try:
        print("Testing warmup...")
        chat_handler = get_chat_handler()
        result = chat_handler.warmup_model()
        
        print(f"Warmup result: {result}")
        return result["success"]
        
    except Exception as e:
        print(f"Warmup exception: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_warmup()
    print("WARMUP RESULT:", "SUCCESS" if success else "FAILED")