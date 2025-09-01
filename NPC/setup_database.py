"""
Direct database setup script from project root
Fixes import path issues by running from correct directory
"""

import os
import sys
from pathlib import Path

# Ensure we're in the correct directory
project_root = Path(__file__).parent
os.chdir(project_root)

# Add project to Python path
sys.path.insert(0, str(project_root))

def setup_database():
    """Initialize database and create sample data"""
    try:
        print("Initializing NPC database...")
        
        # Import and run database initialization
        from backend.models.database import create_tables, get_database_session, PromptTemplateModel
        from backend.config import STATS_CONFIG
        
        # Create tables
        create_tables()
        print("Database tables created")
        
        # Populate with template data
        from database.init_db import populate_prompt_templates
        populate_prompt_templates()
        
        # Create sample NPCs
        from database.sample_data import create_sample_npcs
        create_sample_npcs()
        
        print("Database setup completed successfully!")
        return True
        
    except Exception as e:
        print(f"Database setup failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = setup_database()
    if not success:
        input("Press Enter to continue...")
        sys.exit(1)