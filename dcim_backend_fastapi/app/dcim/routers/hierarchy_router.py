from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select

from app.db.session import get_db
from app.models.entity_models import Location, Building, Wing, Floor, Datacenter, Rack

router = APIRouter(prefix="/api/dcim", tags=["Hierarchy"])

@router.get("/hierarchy", response_model=List[dict])
def get_hierarchy(db: Session = Depends(get_db)):
    """
    Returns the full infrastructure hierarchy:
    Location -> Buildings -> Wings -> Floors -> Datacenters -> Racks
    """
    # Use selectinload to extensively prefetch the relationships
    # This is efficient for assembling the full tree in fewer round-trips
    stmt = (
        select(Location)
        .options(
            selectinload(Location.buildings)
            .selectinload(Building.wings)
            .selectinload(Wing.floors)
            .selectinload(Floor.datacenters)
            .selectinload(Datacenter.racks)
            .selectinload(Rack.devices)
        )
    )
    
    locations = db.execute(stmt).scalars().all()
    
    # We construct the dictionaries manually to ensure a clean recursive structure
    # avoiding potential circular reference issues with Pydantic recursion if not carefully managed
    result = []
    
    for loc in locations:
        loc_data = {
            "id": loc.id,
            "name": loc.name,
            "type": "Location",
            "children": []
        }
        
        for bldg in loc.buildings:
            bldg_data = {
                "id": bldg.id,
                "name": bldg.name,
                "type": "Building",
                "children": []
            }
            
            for wing in bldg.wings:
                wing_data = {
                    "id": wing.id,
                    "name": wing.name,
                    "type": "Wing",
                    "children": []
                }
                
                for floor in wing.floors:
                    floor_data = {
                        "id": floor.id,
                        "name": floor.name,
                        "type": "Floor",
                        "children": []
                    }
                    
                    for dc in floor.datacenters:
                        dc_data = {
                            "id": dc.id,
                            "name": dc.name,
                            "type": "Datacenter",
                            "children": []
                        }
                        for rack in dc.racks:
                            # Calculate capacity dynamically to ensure accuracy
                            # Default to 1U if space_required is not set (typical for servers)
                            calculated_used_space = sum((d.space_required or 1) for d in rack.devices)
                            racket_height = rack.height or 42
                            
                            rack_data = {
                                "id": rack.id,
                                "name": rack.name,
                                "type": "Rack",
                                "status": rack.status,
                                "height": racket_height,
                                "used_space": calculated_used_space,
                                "available_space": racket_height - calculated_used_space,
                                "children": [] 
                            }
                            
                            for device in rack.devices:
                                device_data = {
                                    "id": device.id,
                                    "name": device.name,
                                    "type": "Device",
                                    "children": [] # Devices are leaves
                                }
                                rack_data["children"].append(device_data)

                            dc_data["children"].append(rack_data)
                            
                        floor_data["children"].append(dc_data)
                    
                    wing_data["children"].append(floor_data)
                
                bldg_data["children"].append(wing_data)
            
            loc_data["children"].append(bldg_data)
        
        result.append(loc_data)
        
    return result

