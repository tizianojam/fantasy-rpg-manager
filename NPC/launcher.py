#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NPC RPG Manager Launcher
Proper launcher that sets up the Python path correctly
"""

import sys
import os
from pathlib import Path

# Set console encoding to UTF-8 for Windows
if sys.platform.startswith('win'):
    import codecs
    if sys.stdout.encoding != 'utf-8':
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    if sys.stderr.encoding != 'utf-8':
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Add the project root to Python path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

# Now we can import from backend
try:
    from backend.main import run_development_server
    
    if __name__ == "__main__":
        print("NPC RPG Manager - Starting via Launcher")
        run_development_server()
        
except ImportError as e:
    print(f"Import error: {e}")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Python path: {sys.path}")
    sys.exit(1)
except Exception as e:
    print(f"Startup error: {e}")
    sys.exit(1)