from fastapi import APIRouter, HTTPException, Query
from services.maps.kakao_service import get_directions_by_mode

router = APIRouter()

@router.get("/directions")
async def get_directions(
    start_lng: float,
    start_lat: float,
    end_lng: float,
    end_lat: float,
    mode: str = "차량"
):
    try:
        # Convert mode to english if needed, or handle in service
        # kakao_service expects "walk", "car", "transit" or Korean
        
        # Map frontend mode to backend mode if necessary
        mode_map = {
            "도보": "walk",
            "차량": "car",
            "대중교통": "transit"
        }
        api_mode = mode_map.get(mode, "car")
        
        route_data = get_directions_by_mode(
            (start_lat, start_lng),
            (end_lat, end_lng),
            mode
        )
        
        if not route_data:
            raise HTTPException(status_code=404, detail="Route not found")
            
        return route_data
    except Exception as e:
        print(f"Error calculating directions: {e}")
        raise HTTPException(status_code=500, detail=str(e))
