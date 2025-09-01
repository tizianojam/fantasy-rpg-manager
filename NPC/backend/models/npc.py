"""
NPC Business Logic Class with System Prompt Generation
STEP 2: Core NPC functionality with 3-level system prompt assembly
"""

from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from .database import NPCModel, PromptTemplateModel, get_database_session
from backend.config import get_stat_level, PROMPT_CONFIG, NPC_CLASSES

class NPC:
    """
    Business logic class for NPC management
    Handles system prompt generation, validation, and database operations
    """
    
    def __init__(self, npc_model: Optional[NPCModel] = None):
        """
        Initialize NPC from database model or create new
        
        Args:
            npc_model: Optional existing NPCModel from database
        """
        if npc_model:
            self.model = npc_model
            self.id = npc_model.id
        else:
            self.model = NPCModel()
            self.id = None
        
        # Cache for data access after session is closed
        self._cached_data = {}
    
    @property
    def system_prompt(self) -> str:
        """Safe access to system prompt"""
        if 'system_prompt' in self._cached_data:
            return self._cached_data['system_prompt']
        try:
            return self.model.system_prompt or ""
        except Exception:
            return ""
    
    @property
    def nome(self) -> str:
        """Safe access to name"""
        if 'nome' in self._cached_data:
            return self._cached_data['nome']
        try:
            return self.model.nome or ""
        except Exception:
            return ""
    
    @classmethod
    def create_new(cls, nome: str, mestiere: str, **stats) -> 'NPC':
        """
        Create a new NPC with validation
        
        Args:
            nome: Character name (must be unique)
            mestiere: Job/class (must be from predefined list)
            **stats: All required stats (forza, intelligenza, etc.)
            
        Returns:
            New NPC instance
            
        Raises:
            ValueError: If validation fails
        """
        npc = cls()
        
        # Validate required fields
        if not nome or not mestiere:
            raise ValueError("Nome and mestiere are required")
        
        if mestiere not in NPC_CLASSES:
            raise ValueError(f"Mestiere must be one of: {', '.join(NPC_CLASSES)}")
        
        # Set basic info
        npc.model.nome = nome
        npc.model.mestiere = mestiere
        npc.model.livello = stats.get('livello', 1)
        npc.model.background = stats.get('background', '')
        npc.model.fazione = stats.get('fazione', '')
        npc.model.location = stats.get('location', '')
        npc.model.plot = stats.get('plot', '')
        
        # Set and validate stats
        required_stats = ['forza', 'intelligenza', 'agilita', 'carisma', 
                         'aggressivita', 'onesta', 'curiosita', 'coraggio']
        
        for stat_name in required_stats:
            if stat_name not in stats:
                raise ValueError(f"Missing required stat: {stat_name}")
            
            stat_value = stats[stat_name]
            if not npc.validate_stat(stat_name, stat_value):
                raise ValueError(f"Invalid value for {stat_name}: {stat_value}")
            
            setattr(npc.model, stat_name, stat_value)
        
        return npc
    
    @classmethod
    def load_by_id(cls, npc_id: int) -> Optional['NPC']:
        """
        Load NPC from database by ID
        
        Args:
            npc_id: Database ID of the NPC
            
        Returns:
            NPC instance or None if not found
        """
        session = get_database_session()
        try:
            npc_model = session.query(NPCModel).filter(NPCModel.id == npc_id).first()
            if npc_model:
                return cls(npc_model)
            return None
        finally:
            session.close()
    
    @classmethod
    def load_by_name(cls, nome: str) -> Optional['NPC']:
        """
        Load NPC from database by name
        
        Args:
            nome: Character name
            
        Returns:
            NPC instance or None if not found
        """
        session = get_database_session()
        try:
            npc_model = session.query(NPCModel).filter(NPCModel.nome == nome).first()
            if npc_model:
                return cls(npc_model)
            return None
        finally:
            session.close()
    
    def validate_stat(self, stat_name: str, value: int) -> bool:
        """
        Validate stat value is within allowed range
        
        Args:
            stat_name: Name of the stat to validate
            value: Numeric value to check
            
        Returns:
            True if valid, False otherwise
        """
        main_stats = ['forza', 'intelligenza', 'agilita', 'carisma']
        personality_stats = ['aggressivita', 'onesta', 'curiosita', 'coraggio']
        
        if stat_name in main_stats:
            return 1 <= value <= 20
        elif stat_name in personality_stats:
            return 1 <= value <= 10
        elif stat_name == 'livello':
            return 1 <= value <= 100
        
        return False
    
    def generate_system_prompt(self) -> str:
        """
        Generate complete system prompt by assembling text fragments
        Uses 3-level template system based on numeric stats
        
        Returns:
            Complete system prompt text
        """
        session = get_database_session()
        try:
            prompt_parts = []
            
            # 1. Base introduction
            base_intro = PROMPT_CONFIG["base_template"].format(
                nome=self.model.nome,
                mestiere=self.model.mestiere,
                livello=self.model.livello
            )
            prompt_parts.append(base_intro)
            
            # 2. Get stat-based text fragments in priority order
            stat_mappings = [
                ('forza', self.model.forza),
                ('intelligenza', self.model.intelligenza),
                ('agilita', self.model.agilita),
                ('carisma', self.model.carisma),
                ('aggressivita', self.model.aggressivita),
                ('onesta', self.model.onesta),
                ('curiosita', self.model.curiosita),
                ('coraggio', self.model.coraggio)
            ]
            
            for stat_name, stat_value in stat_mappings:
                level = get_stat_level(stat_name, stat_value)
                
                # Query template for this stat and level
                template = session.query(PromptTemplateModel).filter(
                    PromptTemplateModel.categoria == stat_name,
                    PromptTemplateModel.livello == level
                ).first()
                
                if template:
                    prompt_parts.append(template.testo_prompt)
            
            # 3. Add background if provided
            if self.model.background:
                background_text = PROMPT_CONFIG["background_template"].format(
                    background=self.model.background
                )
                prompt_parts.append(background_text)
            
            # 4. Add plot context if provided
            if self.model.plot:
                plot_text = f"Contesto attuale: {self.model.plot}"
                prompt_parts.append(plot_text)
            
            # 5. Add final behavioral instructions
            prompt_parts.append(PROMPT_CONFIG["ending_template"])
            
            # 6. Join all parts with double newlines for readability
            system_prompt = "\n\n".join(prompt_parts)
            
            # 7. Cache the generated prompt
            self.model.system_prompt = system_prompt
            
            return system_prompt
            
        finally:
            session.close()
    
    def save(self) -> bool:
        """
        Save NPC to database (create or update)
        Automatically regenerates system prompt before saving
        
        Returns:
            True if successful, False otherwise
        """
        session = get_database_session()
        try:
            # Generate fresh system prompt before saving
            self.generate_system_prompt()
            
            if self.id is None:
                # New NPC - add to session
                session.add(self.model)
                session.flush()  # Get ID without committing
                self.id = self.model.id
            else:
                # Existing NPC - merge changes
                self.model = session.merge(self.model)
            
            session.commit()
            
            # Store essential data in memory before closing session
            # We can't refresh after commit as the model is detached
            self._cached_data = {
                'id': self.model.id,
                'nome': self.model.nome,
                'system_prompt': self.model.system_prompt,
                'livello': self.model.livello,
                'mestiere': self.model.mestiere
            }
            
            return True
            
        except Exception as e:
            session.rollback()
            print(f"Error saving NPC: {e}")
            return False
        finally:
            session.close()
    
    def delete(self) -> bool:
        """
        Delete NPC from database
        
        Returns:
            True if successful, False otherwise
        """
        if self.id is None:
            return False
            
        session = get_database_session()
        try:
            session.query(NPCModel).filter(NPCModel.id == self.id).delete()
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            print(f"Error deleting NPC: {e}")
            return False
        finally:
            session.close()
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert NPC to dictionary for API serialization
        
        Returns:
            Dictionary representation of NPC
        """
        return {
            'id': self.model.id,
            'nome': self.model.nome,
            'mestiere': self.model.mestiere,
            'livello': self.model.livello,
            'background': self.model.background,
            'fazione': self.model.fazione,
            'location': self.model.location,
            'plot': self.model.plot,
            'stats': {
                'forza': self.model.forza,
                'intelligenza': self.model.intelligenza,
                'agilita': self.model.agilita,
                'carisma': self.model.carisma
            },
            'personality': {
                'aggressivita': self.model.aggressivita,
                'onesta': self.model.onesta,
                'curiosita': self.model.curiosita,
                'coraggio': self.model.coraggio
            },
            'system_prompt': self.model.system_prompt,
            'created_at': self.model.created_at.isoformat() if self.model.created_at else None,
            'updated_at': self.model.updated_at.isoformat() if self.model.updated_at else None
        }
    
    def calculate_power_level(self) -> int:
        """
        Calculate overall power level of NPC based on stats
        Useful for balancing and comparison
        
        Returns:
            Power level (1-100)
        """
        # Weight different stats differently
        main_stats_total = (self.model.forza + self.model.intelligenza + 
                           self.model.agilita + self.model.carisma)
        personality_total = (self.model.aggressivita + self.model.onesta + 
                           self.model.curiosita + self.model.coraggio) * 2  # Scale up
        
        total_power = (main_stats_total + personality_total + self.model.livello) / 1.2
        return min(int(total_power), 100)
    
    def __str__(self):
        return f"{self.model.nome} - {self.model.mestiere} (Lv.{self.model.livello})"
    
    def __repr__(self):
        return f"<NPC(id={self.id}, nome='{self.model.nome}', power_level={self.calculate_power_level()})>"

# Utility functions for NPC management
def list_all_npcs() -> List[NPC]:
    """
    Get all NPCs from database
    
    Returns:
        List of all NPC instances
    """
    session = get_database_session()
    try:
        npc_models = session.query(NPCModel).order_by(NPCModel.nome).all()
        return [NPC(model) for model in npc_models]
    finally:
        session.close()

def search_npcs(query: str) -> List[NPC]:
    """
    Search NPCs by name, job, or background
    
    Args:
        query: Search string
        
    Returns:
        List of matching NPCs
    """
    session = get_database_session()
    try:
        search_pattern = f"%{query}%"
        npc_models = session.query(NPCModel).filter(
            (NPCModel.nome.like(search_pattern)) |
            (NPCModel.mestiere.like(search_pattern)) |
            (NPCModel.background.like(search_pattern))
        ).order_by(NPCModel.nome).all()
        
        return [NPC(model) for model in npc_models]
    finally:
        session.close()

# STEP 2 BUSINESS LOGIC NOTES:
#
# Core NPC Class Features Implemented:
# ✅ create_new() - Factory method with validation
# ✅ load_by_id() / load_by_name() - Database loading  
# ✅ generate_system_prompt() - 3-level template assembly
# ✅ save() / delete() - Database persistence
# ✅ to_dict() - API serialization
# ✅ calculate_power_level() - Balancing utility
#
# System Prompt Generation Process:
# 1. Base intro with name/class/level
# 2. Query database for each stat's text fragment at appropriate level
# 3. Assemble fragments in priority order
# 4. Add background story if provided
# 5. Add behavioral instructions
# 6. Cache result in model.system_prompt
#
# Example generated prompt for Gareth (Forza 18, Intelligenza 6, Aggressività 9):
# "Sei Gareth, un Guerriero di livello 15.
#  Possiedi una forza fisica impressionante... [Level 3 forza template]
#  Hai una mente semplice e diretta... [Level 1 intelligenza template] 
#  Hai un temperamento focoso e reattivo... [Level 3 aggressività template]
#  ..."
#
# Next STEP 3: Extract Ollama client code from NEWS.py
# Then STEP 4: Use these NPC classes in FastAPI endpoints