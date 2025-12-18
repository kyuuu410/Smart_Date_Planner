"""
Base AI Service - Common functionality for AI course generation
"""
import json
import logging
from typing import Optional, Dict, List, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Activity to search keyword mapping
ACTIVITY_MAP = {
    "영화": "영화관",
    "전시회": "전시회/갤러리",
    "공원산책": "공원",
    "쇼핑": "쇼핑몰",
    "노래방": "노래방",
    "방탈출": "방탈출 카페",
    "보드게임": "보드게임 카페",
    "놀이공원": "놀이공원"
}

# Cultural activities that may have event data
CULTURAL_ACTIVITIES = ["전시회", "콘서트", "공연", "뮤지컬", "연극", "미술관", "박물관"]


def get_activity_keyword(activity: str) -> str:
    """Get search keyword for activity type."""
    return ACTIVITY_MAP.get(activity, "공원")


def build_prompt(request) -> str:
    """Build AI prompt for course generation."""
    activity_keyword = get_activity_keyword(request.activity)
    
    return f"""당신은 **연인들을 위한 데이트 코스 전문 큐레이터**입니다.
단순히 리뷰가 많은 곳이 아니라, 실제 커플들이 분위기와 감성을 즐길 수 있는 장소를 추천해야 합니다.

🎯 **데이트 코스 조건:**
- 지역: {request.location}
- 음식: {request.foodCategory}
- 활동: {request.activity}
- 예산: 식사 {request.restaurantBudget}원, 카페 {request.cafeBudget}원
- 분위기: {request.vibe}
- 동행: {request.partner}

🌟 **좋은 데이트 장소의 기준:**
1. **분위기**: 조명이 은은하고, 대화하기 좋은 분위기
2. **인테리어**: 감성적이고 사진 찍기 좋은 공간
3. **좌석 배치**: 연인끼리 편하게 앉을 수 있는 2인석
4. **소음 레벨**: 너무 시끄럽지 않은 곳
5. **특별함**: 일반 프랜차이즈가 아닌 개성 있는 곳

⚠️ **피해야 할 장소:**
- 단순히 유명한 맛집 (줄 서서 기다리는 곳)
- 패밀리 레스토랑, 패스트푸드점
- 너무 밝거나 시끄러운 곳
- 어린이 손님이 많은 곳

다음 JSON 형식으로만 응답하세요:
{{
    "title": "로맨틱한 데이트 코스 제목",
    "description": "감성적인 한 줄 설명 (데이트 분위기 강조)",
    "restaurant_category": "{request.foodCategory}",
    "cafe_category": "카페",
    "activity_category": "{activity_keyword}"
}}

**주의사항:**
- 구체적인 장소명(CGV, 스타벅스 등)은 절대 포함하지 마세요
- 제공된 카테고리만 사용하세요
- 반드시 유효한 JSON만 출력하세요"""


def parse_ai_response(text: str) -> dict:
    """Parse AI response, handling markdown code blocks."""
    if "```json" in text:
        start = text.find("```json") + 7
        end = text.find("```", start)
        text = text[start:end].strip()
    elif "```" in text:
        start = text.find("```") + 3
        end = text.find("```", start)
        text = text[start:end].strip()
    
    text = text.strip()
    
    if text.startswith("["):
        json_start = text.find("{")
        json_end = text.find("}", json_start) + 1
        if json_start != -1 and json_end > json_start:
            text = text[json_start:json_end]
    else:
        json_start = text.find("{")
        json_end = text.rfind("}") + 1
        if json_start != -1 and json_end > json_start:
            text = text[json_start:json_end]
    
    return json.loads(text.strip())


def find_best_place_for_budget(places: List[dict], target_budget: int, place_type: str, location: str) -> Optional[dict]:
    """Find the best place within budget range."""
    from services.maps.blog_search import get_place_price_info
    
    if not places:
        return None
    
    candidates_with_price = []
    for place in places[:3]:
        price_info = get_place_price_info(
            place["name"], 
            location, 
            place.get("category", ""), 
            place_type=place_type
        )
        if price_info and price_info.get("price"):
            price = price_info["price"]
            place["estimatedPrice"] = price
            place["price_source"] = price_info.get("source", "unknown")
            candidates_with_price.append((place, price))
            logger.info(f"Price found for {place['name']}: {price:,}원")
        else:
            candidates_with_price.append((place, None))
    
    budget_margin = 15000
    best_match = None
    
    for place, price in candidates_with_price:
        if price is None:
            if best_match is None:
                best_match = place
            continue
        
        if target_budget - budget_margin <= price <= target_budget + budget_margin:
            logger.info(f"Budget match: {place['name']} ({price:,}원)")
            return place
        
        if best_match is None:
            best_match = place
    
    return best_match


def build_step(step_id: int, step_type: str, place: dict, category_desc: str, time: str = "60분") -> dict:
    """Build a course step from place data."""
    return {
        "id": step_id,
        "type": step_type,
        "name": place["name"],
        "description": f"{category_desc} 추천",
        "category": place["category"],
        "location": place["address"],
        "time": time,
        "rating": 4.5,
        "lat": place["lat"],
        "lng": place["lng"],
        "estimatedPrice": place.get("estimatedPrice")
    }


def build_move_step(step_id: int, start_id: int, end_id: int, mode: str = "walking") -> dict:
    """Build a move step."""
    return {
        "id": step_id,
        "type": "move",
        "mode": mode,
        "duration": "10분",
        "distance": "500m",
        "startId": start_id,
        "endId": end_id
    }


def add_cultural_event_info(activity_step: dict, request) -> dict:
    """Add cultural event info to activity step if applicable."""
    is_cultural = any(act in request.activity for act in CULTURAL_ACTIVITIES)
    
    if not is_cultural:
        return activity_step
    
    try:
        from services.culture.culture_api import CulturePortalAPI, get_location_info, get_realm_code
        
        culture_api = CulturePortalAPI()
        location_info = get_location_info(request.location)
        realm_code = get_realm_code(request.activity)
        
        if realm_code:
            events = culture_api.search_events_by_realm(
                realm_code=realm_code,
                sido=location_info.get("sido"),
                num_rows=5
            )
        else:
            events = culture_api.search_events_by_region(
                sido=location_info.get("sido"),
                sigungu=location_info.get("sigungu"),
                service_type="A",
                num_rows=5
            )
        
        if events:
            event = events[0]
            activity_step["is_cultural_event"] = True
            activity_step["event_title"] = event.get("title", "")
            activity_step["event_dates"] = f"{event.get('startDate', '')} ~ {event.get('endDate', '')}"
            activity_step["event_place"] = event.get("place", "")
            activity_step["event_realm"] = event.get("realmName", "")
            
            if event.get("gpsX") and event.get("gpsY"):
                activity_step["lng"] = float(event["gpsX"])
                activity_step["lat"] = float(event["gpsY"])
            
            if event.get("place"):
                activity_step["name"] = event.get("place", activity_step["name"])
            if event.get("title"):
                activity_step["description"] = event.get("title", "")
            
            logger.info(f"Added cultural event: {event.get('title')}")
    except Exception as e:
        logger.warning(f"Failed to fetch cultural event data: {e}")
    
    return activity_step


def build_course_response(title: str, description: str, steps: List[dict], request) -> dict:
    """Build final course response."""
    return {
        "title": title,
        "description": description,
        "totalTime": "약 3시간",
        "totalDistance": "1.5km",
        "cost": f"{request.restaurantBudget + request.cafeBudget}원",
        "steps": steps
    }
