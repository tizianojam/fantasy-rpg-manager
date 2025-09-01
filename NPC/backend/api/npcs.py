"""
NPC Management API Endpoints
STEP 4: Complete CRUD operations for NPC management
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from backend.models.npc import NPC, list_all_npcs, search_npcs
from backend.config import NPC_CLASSES, STATS_CONFIG

npc_router = APIRouter()

# Pydantic models for request/response validation
class NPCStatsModel(BaseModel):
    forza: int = Field(..., ge=1, le=20, description="Physical strength (1-20)")
    intelligenza: int = Field(..., ge=1, le=20, description="Intelligence (1-20)")
    agilita: int = Field(..., ge=1, le=20, description="Agility (1-20)")
    carisma: int = Field(..., ge=1, le=20, description="Charisma (1-20)")

class NPCPersonalityModel(BaseModel):
    aggressivita: int = Field(..., ge=1, le=10, description="Aggressiveness (1-10)")
    onesta: int = Field(..., ge=1, le=10, description="Honesty (1-10)")
    curiosita: int = Field(..., ge=1, le=10, description="Curiosity (1-10)")
    coraggio: int = Field(..., ge=1, le=10, description="Courage (1-10)")

class CreateNPCModel(BaseModel):
    nome: str = Field(..., min_length=1, max_length=100, description="NPC name")
    mestiere: str = Field(..., description="Job/class from predefined list")
    livello: int = Field(default=1, ge=1, le=100, description="Character level")
    background: Optional[str] = Field(default="", description="Character background story")
    fazione: Optional[str] = Field(default="", max_length=100, description="Faction/group")
    location: Optional[str] = Field(default="", max_length=100, description="Current location")
    plot: Optional[str] = Field(default="", description="Plot context for game scenarios")
    stats: NPCStatsModel
    personality: NPCPersonalityModel

class UpdateNPCModel(BaseModel):
    nome: Optional[str] = Field(None, min_length=1, max_length=100)
    mestiere: Optional[str] = None
    livello: Optional[int] = Field(None, ge=1, le=100)
    background: Optional[str] = None
    fazione: Optional[str] = Field(None, max_length=100)
    location: Optional[str] = Field(None, max_length=100)
    plot: Optional[str] = None
    stats: Optional[NPCStatsModel] = None
    personality: Optional[NPCPersonalityModel] = None

# NPC Management Endpoints

@npc_router.get("/npcs", response_model=Dict[str, Any])
async def get_all_npcs(
    limit: int = Query(default=50, ge=1, le=200, description="Maximum number of NPCs to return"),
    search: Optional[str] = Query(default=None, description="Search query for name, job, or background")
) -> Dict[str, Any]:
    """
    Get list of all NPCs or search NPCs by query
    
    Args:
        limit: Maximum number of results
        search: Optional search string
        
    Returns:
        Dictionary with NPC list and metadata
    """
    try:
        if search:
            npcs = search_npcs(search)
        else:
            npcs = list_all_npcs()
        
        # Apply limit
        npcs = npcs[:limit]
        
        # Convert to dictionaries
        npc_data = [npc.to_dict() for npc in npcs]
        
        return {
            "npcs": npc_data,
            "total": len(npc_data),
            "limit": limit,
            "search_query": search
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving NPCs: {str(e)}")

@npc_router.get("/npcs/{npc_id}", response_model=Dict[str, Any])
async def get_npc_by_id(npc_id: int) -> Dict[str, Any]:
    """
    Get a specific NPC by ID
    
    Args:
        npc_id: Database ID of the NPC
        
    Returns:
        NPC data dictionary
    """
    npc = NPC.load_by_id(npc_id)
    if not npc:
        raise HTTPException(status_code=404, detail=f"NPC with ID {npc_id} not found")
    
    return npc.to_dict()

@npc_router.post("/npcs", response_model=Dict[str, Any])
async def create_npc(npc_data: CreateNPCModel) -> Dict[str, Any]:
    """
    Create a new NPC
    
    Args:
        npc_data: NPC creation data
        
    Returns:
        Created NPC data with generated system prompt
    """
    # Validate job/class
    if npc_data.mestiere not in NPC_CLASSES:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid mestiere. Must be one of: {', '.join(NPC_CLASSES)}"
        )
    
    # Check for duplicate name
    existing_npc = NPC.load_by_name(npc_data.nome)
    if existing_npc:
        raise HTTPException(
            status_code=400,
            detail=f"NPC with name '{npc_data.nome}' already exists"
        )
    
    try:
        # Create NPC with all provided data
        create_data = {
            "nome": npc_data.nome,
            "mestiere": npc_data.mestiere,
            "livello": npc_data.livello,
            "background": npc_data.background,
            "fazione": npc_data.fazione,
            "location": npc_data.location,
            "plot": npc_data.plot,
            # Flatten stats
            **npc_data.stats.dict(),
            # Flatten personality
            **npc_data.personality.dict()
        }
        
        npc = NPC.create_new(**create_data)
        
        # Save to database (generates system prompt)
        if not npc.save():
            raise HTTPException(status_code=500, detail="Failed to save NPC to database")
        
        return {
            "message": "NPC created successfully",
            "npc": npc.to_dict()
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating NPC: {str(e)}")

@npc_router.put("/npcs/{npc_id}", response_model=Dict[str, Any])
async def update_npc(npc_id: int, update_data: UpdateNPCModel) -> Dict[str, Any]:
    """
    Update an existing NPC
    
    Args:
        npc_id: Database ID of the NPC to update
        update_data: Fields to update
        
    Returns:
        Updated NPC data
    """
    # Load existing NPC
    npc = NPC.load_by_id(npc_id)
    if not npc:
        raise HTTPException(status_code=404, detail=f"NPC with ID {npc_id} not found")
    
    try:
        # Update basic fields if provided
        if update_data.nome is not None:
            # Check for name conflicts (excluding current NPC)
            existing_npc = NPC.load_by_name(update_data.nome)
            if existing_npc and existing_npc.id != npc_id:
                raise HTTPException(
                    status_code=400,
                    detail=f"NPC with name '{update_data.nome}' already exists"
                )
            npc.model.nome = update_data.nome
        
        if update_data.mestiere is not None:
            if update_data.mestiere not in NPC_CLASSES:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid mestiere. Must be one of: {', '.join(NPC_CLASSES)}"
                )
            npc.model.mestiere = update_data.mestiere
        
        if update_data.livello is not None:
            npc.model.livello = update_data.livello
        
        if update_data.background is not None:
            npc.model.background = update_data.background
        
        if update_data.fazione is not None:
            npc.model.fazione = update_data.fazione
        
        if update_data.location is not None:
            npc.model.location = update_data.location
            
        if update_data.plot is not None:
            npc.model.plot = update_data.plot
        
        # Update stats if provided
        if update_data.stats is not None:
            npc.model.forza = update_data.stats.forza
            npc.model.intelligenza = update_data.stats.intelligenza
            npc.model.agilita = update_data.stats.agilita
            npc.model.carisma = update_data.stats.carisma
        
        # Update personality if provided
        if update_data.personality is not None:
            npc.model.aggressivita = update_data.personality.aggressivita
            npc.model.onesta = update_data.personality.onesta
            npc.model.curiosita = update_data.personality.curiosita
            npc.model.coraggio = update_data.personality.coraggio
        
        # Save changes (regenerates system prompt)
        if not npc.save():
            raise HTTPException(status_code=500, detail="Failed to save NPC changes")
        
        return {
            "message": "NPC updated successfully",
            "npc": npc.to_dict()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating NPC: {str(e)}")

@npc_router.delete("/npcs/{npc_id}", response_model=Dict[str, Any])
async def delete_npc(npc_id: int) -> Dict[str, Any]:
    """
    Delete an NPC
    
    Args:
        npc_id: Database ID of the NPC to delete
        
    Returns:
        Deletion confirmation
    """
    npc = NPC.load_by_id(npc_id)
    if not npc:
        raise HTTPException(status_code=404, detail=f"NPC with ID {npc_id} not found")
    
    try:
        if not npc.delete():
            raise HTTPException(status_code=500, detail="Failed to delete NPC from database")
        
        return {
            "message": f"NPC '{npc.model.nome}' deleted successfully",
            "deleted_npc_id": npc_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting NPC: {str(e)}")

# Configuration and metadata endpoints

@npc_router.get("/npcs/config/classes", response_model=List[str])
async def get_available_classes() -> List[str]:
    """
    Get list of available NPC classes/jobs
    
    Returns:
        List of predefined NPC classes
    """
    return NPC_CLASSES

@npc_router.get("/npcs/config/stats", response_model=Dict[str, Any])
async def get_stats_configuration() -> Dict[str, Any]:
    """
    Get configuration for NPC stats including ranges and level mapping
    
    Returns:
        Stats configuration with ranges and level thresholds
    """
    return STATS_CONFIG

@npc_router.get("/npcs/{npc_id}/system-prompt", response_model=Dict[str, Any])
async def get_npc_system_prompt(npc_id: int) -> Dict[str, Any]:
    """
    Get the generated system prompt for an NPC
    Useful for debugging prompt generation
    
    Args:
        npc_id: Database ID of the NPC
        
    Returns:
        System prompt and generation metadata
    """
    npc = NPC.load_by_id(npc_id)
    if not npc:
        raise HTTPException(status_code=404, detail=f"NPC with ID {npc_id} not found")
    
    # Generate fresh system prompt if needed
    if not npc.model.system_prompt:
        npc.generate_system_prompt()
        npc.save()
    
    return {
        "npc": {
            "id": npc.model.id,
            "nome": npc.model.nome,
            "mestiere": npc.model.mestiere
        },
        "system_prompt": npc.model.system_prompt,
        "prompt_length": len(npc.model.system_prompt),
        "last_updated": npc.model.updated_at.isoformat() if npc.model.updated_at else None
    }

# Prompt Template Management Endpoints

@npc_router.get("/prompts/{categoria}", response_model=List[Dict[str, Any]])
async def get_prompt_templates(categoria: str) -> List[Dict[str, Any]]:
    """
    Get all prompt templates for a specific characteristic
    
    Args:
        categoria: Name of characteristic (forza, intelligenza, etc.)
        
    Returns:
        List of templates with level information
    """
    from backend.models.database import get_database_session, PromptTemplateModel
    
    # Validate categoria
    valid_categories = ['forza', 'intelligenza', 'agilita', 'carisma', 
                       'aggressivita', 'onesta', 'curiosita', 'coraggio']
    
    if categoria not in valid_categories:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid categoria. Must be one of: {', '.join(valid_categories)}"
        )
    
    session = get_database_session()
    try:
        templates = session.query(PromptTemplateModel).filter(
            PromptTemplateModel.categoria == categoria
        ).order_by(PromptTemplateModel.livello).all()
        
        return [{
            'categoria': t.categoria,
            'livello': t.livello,
            'testo_prompt': t.testo_prompt,
            'descrizione': t.descrizione
        } for t in templates]
        
    finally:
        session.close()

@npc_router.put("/prompts/{categoria}/{livello}", response_model=Dict[str, Any])
async def update_prompt_template(categoria: str, livello: int, request: Dict[str, str]) -> Dict[str, Any]:
    """
    Update a specific prompt template
    
    Args:
        categoria: Characteristic name
        livello: Level (1-4)  
        request: {"testo_prompt": "new template text"}
        
    Returns:
        Success message with updated template info
    """
    from backend.models.database import get_database_session, PromptTemplateModel
    
    # Validate parameters
    valid_categories = ['forza', 'intelligenza', 'agilita', 'carisma', 
                       'aggressivita', 'onesta', 'curiosita', 'coraggio']
    
    if categoria not in valid_categories:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid categoria. Must be one of: {', '.join(valid_categories)}"
        )
    
    if livello < 1 or livello > 4:
        raise HTTPException(
            status_code=400,
            detail="Livello must be between 1 and 4"
        )
    
    if 'testo_prompt' not in request:
        raise HTTPException(
            status_code=400,
            detail="Missing 'testo_prompt' in request body"
        )
    
    session = get_database_session()
    try:
        template = session.query(PromptTemplateModel).filter(
            PromptTemplateModel.categoria == categoria,
            PromptTemplateModel.livello == livello
        ).first()
        
        if not template:
            raise HTTPException(
                status_code=404,
                detail=f"Template for {categoria} level {livello} not found"
            )
        
        # Update template
        template.testo_prompt = request['testo_prompt'].strip()
        session.commit()
        
        return {
            "message": f"Template updated successfully for {categoria} level {livello}",
            "categoria": categoria,
            "livello": livello,
            "testo_prompt": template.testo_prompt
        }
        
    except Exception as e:
        session.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update template: {str(e)}"
        )
    finally:
        session.close()

# STEP 4 NPC API ENDPOINTS NOTES:
#
# ✅ Complete CRUD operations implemented:
# - GET /api/npcs - List all NPCs with search and pagination
# - GET /api/npcs/{id} - Get specific NPC
# - POST /api/npcs - Create new NPC with validation
# - PUT /api/npcs/{id} - Update existing NPC
# - DELETE /api/npcs/{id} - Delete NPC
#
# ✅ Additional utility endpoints:
# - GET /api/npcs/config/classes - Available NPC classes
# - GET /api/npcs/config/stats - Stats configuration
# - GET /api/npcs/{id}/system-prompt - Debug system prompt
#
# ✅ Validation and error handling:
# - Pydantic models for request validation
# - Range checks for all stats (1-20 main, 1-10 personality)
# - Duplicate name prevention
# - Proper HTTP status codes
# - Structured error responses
#
# ✅ Integration features:
# - Automatic system prompt generation on create/update
# - Search functionality across name/job/background
# - Pagination with configurable limits
# - Full NPC data serialization via to_dict()
#
# Ready for frontend integration - all endpoints return structured JSON
# Next: Chat API endpoints (backend/api/chat.py)