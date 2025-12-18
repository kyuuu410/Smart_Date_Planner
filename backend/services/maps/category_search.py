"""
Category-specific search functions for different types of places.
Each category has its own search strategy and fallback logic.
"""
import os
import requests
from dotenv import load_dotenv
from .place_search import haversine_distance

load_dotenv()

SEARCH_CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
SEARCH_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")

def search_restaurant(location: str, category: str, reference_coords=None, transport_mode="도보"):
    """
    Search for DATE-WORTHY restaurants with good ambiance, not just popular ones.
    """
    # Distance limits based on transport mode
    DISTANCE_LIMITS = {
        "도보": 500,      # 500m for walking
        "차량": 5000,     # 5km for driving
        "대중교통": 10000  # 10km for public transport
    }
    max_distance = DISTANCE_LIMITS.get(transport_mode, 500)
    
    # Prioritize date-friendly keywords over just "맛집"
    search_queries = [
        f"{location} {category} 데이트",           # 데이트 레스토랑
        f"{location} {category} 분위기좋은",       # 분위기 좋은 곳
        f"{location} {category} 감성",             # 감성 있는 곳
        f"{location} {category} 레스토랑",         # 일반 레스토랑
        f"{location} {category} 맛집"              # Fallback to 맛집
    ]
    
    return _search_with_fallback(search_queries, reference_coords, max_distance, count=3)


def search_cafe(location: str, reference_coords=None, transport_mode="도보"):
    """
    Search for DATE-WORTHY cafes with romantic/cozy atmosphere.
    """
    DISTANCE_LIMITS = {
        "도보": 800,      # Slightly more relaxed for cafes
        "차량": 5000,
        "대중교통": 10000
    }
    max_distance = DISTANCE_LIMITS.get(transport_mode, 800)
    
    # Prioritize ambiance over popularity
    search_queries = [
        f"{location} 감성카페",                    # 감성 카페
        f"{location} 분위기좋은 카페",             # 분위기 좋은 카페
        f"{location} 데이트카페",                  # 데이트 전용 카페
        f"{location} 루프탑카페",                  # 루프탑 (로맨틱)
        f"{location} 디저트카페",                  # 디저트 카페
        f"{location} 카페"                         # Fallback
    ]
    
    return _search_with_fallback(search_queries, reference_coords, max_distance, count=3)


def search_activity(location: str, activity_keyword: str, reference_coords=None, transport_mode="도보"):
    """
    Search for activity places with very relaxed distance requirements.
    Activities like movie theaters or museums may be further away.
    For exhibitions/performances, uses Culture Portal API for real event data.
    """
    # For exhibitions/performances, try Culture Portal API first
    if activity_keyword in ["전시회/갤러리", "공연"]:
        try:
            from services.culture.culture_api import CulturePortalAPI, get_location_info
            
            culture_api = CulturePortalAPI()
            location_info = get_location_info(location)
            
            # Search for cultural events
            events = culture_api.search_events_by_region(
                sido=location_info.get("sido", location),
                sigungu=location_info.get("sigungu"),
                realm_code="A"  # A: 공연/전시
            )
            
            if events:
                # Convert events to place format
                places = []
                for event in events[:3]:  # Top 3 events
                    # Extract coordinates
                    try:
                        gps_x = float(event.get("gpsX", 0))
                        gps_y = float(event.get("gpsY", 0))
                        
                        if gps_x == 0 or gps_y == 0:
                            continue  # Skip events without coordinates
                        
                        place = {
                            "name": event.get("place", "문화공간"),
                            "address": event.get("addr", ""),
                            "roadAddress": "",
                            "category": "전시회/공연",
                            "lat": gps_y,
                            "lng": gps_x,
                            # Event-specific fields
                            "event_title": event.get("title", ""),
                            "event_dates": f"{event.get('startDate', '')} ~ {event.get('endDate', '')}",
                            "is_cultural_event": True
                        }
                        
                        # Distance filtering if reference coords provided
                        if reference_coords:
                            ref_lat, ref_lng = reference_coords
                            from .place_search import haversine_distance
                            dist = haversine_distance(ref_lat, ref_lng, gps_y, gps_x)
                            place["distance_from_ref"] = dist
                            
                            # More relaxed distance for cultural events but still walkable
                            max_distance = 15000 if transport_mode == "대중교통" else (5000 if transport_mode == "차량" else 1500)
                            if dist > max_distance:
                                continue
                        
                        places.append(place)
                        
                    except (ValueError, TypeError) as e:
                        print(f"⚠️ Error parsing event coordinates: {e}")
                        continue
                
                if places:
                    print(f"🎭 Found {len(places)} cultural events from Culture Portal API")
                    return places
                    
        except Exception as e:
            print(f"⚠️ Culture Portal API failed, falling back to Naver search: {e}")
    
    # Fallback to Naver search for other activities or if Culture API fails
    # Much more relaxed distance for activities
    DISTANCE_LIMITS = {
        "도보": 1000,     # 1km for walking (reduced from 2km)
        "차량": 10000,    # 10km for driving
        "대중교통": 15000 # 15km for public transport
    }
    max_distance = DISTANCE_LIMITS.get(transport_mode, 1000)
    
    # Activity-specific search strategies
    activity_queries = {
        "영화관": [
            f"{location} 영화관",
            f"{location} CGV",
            f"{location} 롯데시네마",
            f"{location} 메가박스"
        ],
        "전시회/갤러리": [
            f"{location} 전시회",
            f"{location} 갤러리",
            f"{location} 미술관"
        ],
        "공원": [
            f"{location} 공원",
            f"{location} 산책로",
            f"{location} 호수공원"
        ],
        "쇼핑몰": [
            f"{location} 쇼핑몰",
            f"{location} 백화점",
            f"{location} 아울렛"
        ],
        "노래방": [
            f"{location} 노래방",
            f"{location} 코인노래방"
        ],
        "방탈출 카페": [
            f"{location} 방탈출",
            f"{location} 방탈출카페"
        ],
        "보드게임 카페": [
            f"{location} 보드게임",
            f"{location} 보드게임카페"
        ],
        "놀이공원": [
            f"{location} 놀이공원",
            f"{location} 테마파크"
        ]
    }
    
    search_queries = activity_queries.get(activity_keyword, [f"{location} {activity_keyword}"])
    
    return _search_with_fallback(search_queries, reference_coords, max_distance, count=3)


def _search_with_fallback(search_queries: list, reference_coords, max_distance: int, count: int = 3):
    """
    Try multiple search queries with fallback logic.
    Returns the first successful result.
    """
    if not SEARCH_CLIENT_ID or not SEARCH_CLIENT_SECRET:
        print("⚠️ Naver Search API keys missing")
        return []
    
    url = "https://openapi.naver.com/v1/search/local.json"
    headers = {
        "X-Naver-Client-Id": SEARCH_CLIENT_ID,
        "X-Naver-Client-Secret": SEARCH_CLIENT_SECRET
    }
    
    # Negative keywords
    NEGATIVE_KEYWORDS = [
        "키즈", "어린이", "초등", "학교", "아파트", "유치원",
        "어린이집", "독서실", "PC방", "요양병원",
        "화장실", "공중화장실", "주차장", "휴게소", "편의점",
        "ATM", "은행", "병원", "약국", "세탁소", "부동산",
        "학원", "도서관", "관공서", "주민센터", "경찰서",
        "소방서", "우체국", "파출소", "보건소"
    ]
    
    for query in search_queries:
        params = {
            "query": query,
            "display": 10,
            "sort": "random"
        }
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                candidates = []
                
                for item in data.get("items", []):
                    title = item.get("title", "").replace("<b>", "").replace("</b>", "")
                    category_name = item.get("category", "")
                    
                    # Filter negative keywords
                    if any(keyword in title for keyword in NEGATIVE_KEYWORDS) or \
                       any(keyword in category_name for keyword in NEGATIVE_KEYWORDS):
                        continue
                    
                    mapx = int(item.get("mapx", 0))
                    mapy = int(item.get("mapy", 0))
                    
                    if mapx and mapy:
                        lng = mapx / 10000000.0
                        lat = mapy / 10000000.0
                        
                        place_data = {
                            "name": title,
                            "address": item.get("address", ""),
                            "roadAddress": item.get("roadAddress", ""),
                            "category": category_name,
                            "lng": lng,
                            "lat": lat
                        }
                        
                        # Distance filtering
                        if reference_coords:
                            ref_lat, ref_lng = reference_coords
                            dist = haversine_distance(ref_lat, ref_lng, lat, lng)
                            place_data["distance_from_ref"] = dist
                            
                            if dist > max_distance:
                                continue
                        
                        candidates.append(place_data)
                
                # If we found results, return them
                if candidates:
                    if reference_coords:
                        candidates.sort(key=lambda x: x["distance_from_ref"])
                    
                    result = candidates[:count]
                    print(f"✅ Found {len(result)} places for '{query}' (max {max_distance}m)")
                    return result
                    
        except Exception as e:
            print(f"❌ Error searching '{query}': {e}")
            continue
    
    # No results found with any query
    print(f"⚠️ No places found after trying {len(search_queries)} queries")
    return []
