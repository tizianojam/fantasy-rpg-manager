"""
Database configuration and models for NPC RPG Manager
STEP 2: SQLAlchemy ORM with 3-level system prompt architecture
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, CheckConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
from pathlib import Path

# Import configuration
from backend.config import DATABASE_URL, STATS_CONFIG

# Create database directory if it doesn't exist
database_dir = Path(__file__).parent.parent.parent / "database"
database_dir.mkdir(exist_ok=True)

# SQLAlchemy setup
Base = declarative_base()
engine = create_engine(DATABASE_URL, echo=True)  # echo=True for debugging
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class NPCModel(Base):
    """
    NPC (Non-Player Character) database model
    Stores numeric stats that will be converted to text via prompt_templates
    """
    __tablename__ = "npcs"
    
    # Primary key
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Basic info
    nome = Column(String(100), nullable=False, unique=True)
    mestiere = Column(String(50), nullable=False)
    livello = Column(Integer, default=1, nullable=False)
    background = Column(Text)
    fazione = Column(String(100))
    location = Column(String(100))
    plot = Column(Text)  # Contesto di trama per il gioco che utilizza l'NPC
    
    # Main stats (1-20) - Will map to 3 levels each
    forza = Column(Integer, nullable=False)
    intelligenza = Column(Integer, nullable=False) 
    agilita = Column(Integer, nullable=False)
    carisma = Column(Integer, nullable=False)
    
    # Personality stats (1-10) - Will map to 3 levels each  
    aggressivita = Column(Integer, nullable=False)
    onesta = Column(Integer, nullable=False)
    curiosita = Column(Integer, nullable=False)
    coraggio = Column(Integer, nullable=False)
    
    # Generated system prompt cache (will be regenerated when stats change)
    system_prompt = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Add check constraints for stat ranges
    __table_args__ = (
        CheckConstraint('forza >= 1 AND forza <= 20', name='check_forza_range'),
        CheckConstraint('intelligenza >= 1 AND intelligenza <= 20', name='check_intelligenza_range'),
        CheckConstraint('agilita >= 1 AND agilita <= 20', name='check_agilita_range'),
        CheckConstraint('carisma >= 1 AND carisma <= 20', name='check_carisma_range'),
        CheckConstraint('aggressivita >= 1 AND aggressivita <= 10', name='check_aggressivita_range'),
        CheckConstraint('onesta >= 1 AND onesta <= 10', name='check_onesta_range'),
        CheckConstraint('curiosita >= 1 AND curiosita <= 10', name='check_curiosita_range'),
        CheckConstraint('coraggio >= 1 AND coraggio <= 10', name='check_coraggio_range'),
        CheckConstraint('livello >= 1 AND livello <= 100', name='check_livello_range'),
    )
    
    def __repr__(self):
        return f"<NPC(id={self.id}, nome='{self.nome}', mestiere='{self.mestiere}', livello={self.livello})>"
    
    def __str__(self):
        return f"{self.nome} - {self.mestiere} livello {self.livello}"

class PromptTemplateModel(Base):
    """
    System prompt templates for 3-level characteristic system
    Each NPC characteristic (forza, intelligenza, etc.) has 3 text variants
    """
    __tablename__ = "prompt_templates"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    categoria = Column(String(50), nullable=False)  # 'forza', 'intelligenza', 'aggressivita', etc.
    livello = Column(Integer, nullable=False)       # 1, 2, or 3
    testo_prompt = Column(Text, nullable=False)     # Text fragment for this level
    ordine_priorita = Column(Integer, default=0)    # Order in final system prompt
    descrizione = Column(String(200))               # Human-readable description
    
    # Ensure unique combinations  
    __table_args__ = (
        CheckConstraint('livello >= 1 AND livello <= 4', name='check_livello_template_range'),
    )
    
    def __repr__(self):
        return f"<PromptTemplate(categoria='{self.categoria}', livello={self.livello})>"
    
    def __str__(self):
        return f"{self.categoria.title()} - Livello {self.livello}"

class ChatHistoryModel(Base):
    """
    Optional: Store chat history between user and NPCs
    For future implementation in STEP 7
    """
    __tablename__ = "chat_history"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    npc_id = Column(Integer, nullable=False)  # Foreign key to NPCs
    user_message = Column(Text, nullable=False)
    npc_response = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<ChatHistory(npc_id={self.npc_id}, timestamp={self.timestamp})>"

# Database utility functions
def get_database_session():
    """Get a database session for operations"""
    return SessionLocal()

def create_tables():
    """Create all tables in the database"""
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully")

def drop_tables():
    """Drop all tables (for testing/reset)"""
    Base.metadata.drop_all(bind=engine)
    print("Database tables dropped")

def reset_database():
    """Reset database completely"""
    drop_tables()
    create_tables()

# STEP 2 NOTES FOR DEVELOPER:
# 
# Database Models Implemented:
# ✅ NPCModel - Main NPC data with numeric stats
# ✅ PromptTemplateModel - 3-level text fragments for each characteristic
# ✅ ChatHistoryModel - Future chat storage (STEP 7)
#
# Key Features:
# - Check constraints ensure stat ranges (1-20 for main, 1-10 for personality)
# - Unique NPC names prevent duplicates
# - system_prompt field caches generated prompt
# - updated_at auto-updates when NPC is modified
#
# Next files needed for STEP 2:
# - backend/models/npc.py - Business logic and prompt generation
# - database/init_db.py - Database initialization script  
# - database/prompt_templates.py - Precompiled text fragments
#
# Usage example:
# from backend.models.database import create_tables, get_database_session
# create_tables()
# session = get_database_session()
# npc = NPCModel(nome="Gareth", mestiere="Guerriero", forza=18, intelligenza=6, ...)
# session.add(npc)
# session.commit()