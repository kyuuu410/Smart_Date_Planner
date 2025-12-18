import logging
from fastapi import APIRouter, HTTPException
from models import CourseRequest, CourseResponse
from services.ai.openai_service import generate_course_openai
from services.maps.naver_service import verify_place_with_naver
from services.maps.kakao_service import kakao_geocode, get_directions_by_mode

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/generate", response_model=CourseResponse)
async def generate_course(request: CourseRequest):
    try:
        # 1. Generate Course with AI
        course_data = await generate_course_openai(request)
        
        # 2. Verify and Enrich with Naver Search, Geocode with Kakao
        valid_steps = []
        for step in course_data.get("steps", []):
            if step["type"] in ["restaurant", "cafe", "activity"] and step.get("name"):
                verified_data = verify_place_with_naver(step["name"])
                if verified_data:
                    step["name"] = verified_data["name"]
                    
                    if verified_data.get("lng") and verified_data.get("lat"):
                        step["lng"] = verified_data["lng"]
                        step["lat"] = verified_data["lat"]
                    elif verified_data.get("roadAddress"):
                        coords = kakao_geocode(verified_data["roadAddress"])
                        if coords:
                            step["lng"], step["lat"] = coords
                
                valid_steps.append(step)
        
        # 3. Calculate Routes based on transport mode
        if len(valid_steps) >= 2:
            route_segments = []
            total_distance = 0
            total_duration = 0
            transport_mode = request.transportMode or "차량"
            
            for i in range(len(valid_steps) - 1):
                start = valid_steps[i]
                end = valid_steps[i + 1]
                
                if start.get("lng") and start.get("lat") and end.get("lng") and end.get("lat"):
                    route_data = get_directions_by_mode(
                        start["lng"], start["lat"],
                        end["lng"], end["lat"],
                        mode=transport_mode
                    )
                    
                    if route_data:
                        route_segments.append({
                            "path": route_data.get("path", []),
                            "distance": route_data.get("distance", 0),
                            "duration": route_data.get("duration", 0),
                            "from": start["name"],
                            "to": end["name"],
                            "segmentIndex": i,
                            "mode": route_data.get("mode", "car")
                        })
                        total_distance += route_data.get("distance", 0)
                        total_duration += route_data.get("duration", 0)
            
            if route_segments:
                course_data["routeSegments"] = route_segments
                course_data["totalDistance"] = f"{total_distance / 1000:.1f}km"
                course_data["totalTime"] = f"{total_duration // 60}분"
                course_data["transportMode"] = transport_mode
        
        return course_data
    except Exception as e:
        logger.error(f"Error in generate_course: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{course_id}")
def get_course_details(course_id: str):
    return {"message": f"Details for course {course_id}"}
