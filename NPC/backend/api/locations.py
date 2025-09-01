"""
API endpoints for location-related operations
Used by the fantasy world map to display NPC locations
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import distinct
from typing import List, Dict
import logging

from backend.models.database import SessionLocal, NPCModel

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/locations", tags=["locations"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
async def get_all_locations(db: Session = Depends(get_db)):
    """
    Get all unique locations from NPCs in the database
    Returns a list of locations with their associated NPCs and colors for the map
    """
    try:
        # Get all NPCs with locations
        npcs_with_locations = db.query(NPCModel).filter(
            NPCModel.location != None,
            NPCModel.location != ""
        ).all()
        
        # Group NPCs by location
        locations_dict = {}
        for npc in npcs_with_locations:
            if npc.location not in locations_dict:
                locations_dict[npc.location] = {
                    "name": npc.location,
                    "npcs": [],
                    "color": generate_location_color(npc.location)
                }
            locations_dict[npc.location]["npcs"].append({
                "id": npc.id,
                "nome": npc.nome,
                "mestiere": npc.mestiere,
                "livello": npc.livello
            })
        
        # Convert to list
        locations = list(locations_dict.values())
        
        logger.info(f"Found {len(locations)} unique locations")
        return locations
        
    except Exception as e:
        logger.error(f"Error fetching locations: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching locations: {str(e)}")

@router.get("/unique", response_model=List[str])
async def get_unique_locations(db: Session = Depends(get_db)):
    """
    Get a simple list of unique location names
    """
    try:
        # Query distinct locations
        locations = db.query(distinct(NPCModel.location)).filter(
            NPCModel.location != None,
            NPCModel.location != ""
        ).all()
        
        # Extract location names from tuples
        location_names = [loc[0] for loc in locations if loc[0]]
        
        logger.info(f"Found {len(location_names)} unique location names")
        return sorted(location_names)
        
    except Exception as e:
        logger.error(f"Error fetching unique locations: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching unique locations: {str(e)}")

@router.get("/{location_name}/npcs")
async def get_npcs_by_location(location_name: str, db: Session = Depends(get_db)):
    """
    Get all NPCs in a specific location
    """
    try:
        npcs = db.query(NPCModel).filter(NPCModel.location == location_name).all()
        
        if not npcs:
            return []
        
        npc_list = []
        for npc in npcs:
            npc_list.append({
                "id": npc.id,
                "nome": npc.nome,
                "mestiere": npc.mestiere,
                "livello": npc.livello,
                "fazione": npc.fazione,
                "forza": npc.forza,
                "intelligenza": npc.intelligenza,
                "agilita": npc.agilita,
                "carisma": npc.carisma
            })
        
        return npc_list
        
    except Exception as e:
        logger.error(f"Error fetching NPCs for location {location_name}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching NPCs: {str(e)}")

def generate_location_color(location_name: str) -> str:
    """
    Generate a consistent color for a location based on its name
    """
    # Define colors for known location types
    color_map = {
        "taverna": "#8B0000",
        "mercato": "#FF6347",
        "tempio": "#FFD700",
        "palazzo": "#4B0082",
        "cattedrale": "#FFD700",
        "biblioteca": "#4B0082",
        "bosco": "#228B22",
        "foresta": "#228B22",
        "montagne": "#696969",
        "accampamento": "#8B4513",
        "fucina": "#C0C0C0",
        "fattoria": "#DEB887",
        "locanda": "#DAA520",
        "quartiere": "#B8860B",
        "torre": "#FF4500",
        "caserma": "#DC143C"
    }
    
    # Check if location name contains any of the keywords
    location_lower = location_name.lower()
    for keyword, color in color_map.items():
        if keyword in location_lower:
            return color
    
    # Default color if no match
    # Generate a color based on the hash of the location name for consistency
    hash_value = hash(location_name)
    hue = abs(hash_value) % 360
    return f"hsl({hue}, 70%, 50%)"