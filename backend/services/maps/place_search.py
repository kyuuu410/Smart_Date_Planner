import os
import requests
from dotenv import load_dotenv

load_dotenv()

SEARCH_CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
SEARCH_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")

import math

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance between two points 
    on the earth (specified in decimal degrees)
    """
    R = 6371000  # Radius of Earth in meters

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2.0) ** 2 + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(delta_lambda / 2.0) ** 2
    
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c

def search_places_by_category(location: str, category: str, count: int = 5, reference_coords: tuple = None, transport_mode: str = "도보"):
    """
    Search for real places in a location by category using Naver Local Search.
    
    Args:
        location: Search location (e.g., "Gangnam")
        category: Place category (e.g., "Pasta")
        count: Number of results to return
        reference_coords: Optional (lat, lng) tuple to filter/sort by distance
        transport_mode: Transportation mode (도보, 차량, 대중교통)
        
    Returns: list of places with coordinates
    """
    if not SEARCH_CLIENT_ID or not SEARCH_CLIENT_SECRET:
        print("⚠️ Naver Search API keys missing")
        return []
    
    # Distance limits based on transport mode
    DISTANCE_LIMITS = {
        "도보": 500,       # 500m for walking
        "차량": 5000,      # 5km for car
        "대중교통": 10000   # 10km for public transport
    }
    
    max_distance = DISTANCE_LIMITS.get(transport_mode, 2000)
    
    # Construct search query
    query = f"{location} {category}"
    
    url = "https://openapi.naver.com/v1/search/local.json"
    headers = {
        "X-Naver-Client-Id": SEARCH_CLIENT_ID,
        "X-Naver-Client-Secret": SEARCH_CLIENT_SECRET
    }
    # Request more results initially to allow for filtering
    params = {
        "query": query,
        "display": 10,  # Fetch more to filter
        "sort": "random"  # Get variety
    }
    
    # Enhanced negative keywords to exclude inappropriate places for dates
    NEGATIVE_KEYWORDS = [
        # Children-related
        "키즈", "어린이", "초등", "학교", "아파트", "유치원", 
        "어린이집", "독서실", "PC방", "요양병원",
        
        # Public facilities
        "화장실", "공중화장실", "주차장", "휴게소", "편의점",
        "ATM", "은행", "병원", "약국", "세탁소", "부동산",
        "학원", "도서관", "관공서", "주민센터", "경찰서",
        "소방서", "우체국", "파출소", "보건소"
    ]
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            candidates = []
            
            for item in data.get("items", []):
                title = item.get("title", "").replace("<b>", "").replace("</b>", "")
                category_name = item.get("category", "")
                description = item.get("description", "").replace("<b>", "").replace("</b>", "")
                
                # 1. Negative Keyword Filtering
                if any(keyword in title for keyword in NEGATIVE_KEYWORDS) or \
                   any(keyword in category_name for keyword in NEGATIVE_KEYWORDS):
                    continue

                mapx = int(item.get("mapx", 0))
                mapy = int(item.get("mapy", 0))
                
                if mapx and mapy:
                    # Convert Katec to WGS84
                    lng = mapx / 10000000.0
                    lat = mapy / 10000000.0
                    
                    # Extract price from description if available
                    price_info = extract_price_from_text(description)
                    
                    place_data = {
                        "name": title,
                        "address": item.get("address", ""),
                        "roadAddress": item.get("roadAddress", ""),
                        "category": category_name,
                        "lng": lng,
                        "lat": lat,
                        "estimatedPrice": price_info  # Add price info
                    }
                    
                    # 2. Spatial Filtering (if reference_coords provided)
                    if reference_coords:
                        ref_lat, ref_lng = reference_coords
                        dist = haversine_distance(ref_lat, ref_lng, lat, lng)
                        place_data["distance_from_ref"] = dist
                        
                        # Filter out places too far based on transport mode
                        if dist > max_distance: 
                            continue
                            
                    candidates.append(place_data)
            
            # Sort by distance if reference_coords provided
            if reference_coords:
                candidates.sort(key=lambda x: x["distance_from_ref"])
                print(f"📏 Sorted {len(candidates)} candidates by distance (max {max_distance}m for {transport_mode})")
            
            # Return requested count
            final_places = candidates[:count]
            print(f"✅ Found {len(final_places)} places for '{query}' (after filtering, mode: {transport_mode})")
            return final_places
        else:
            print(f"⚠️ Naver Search API error: {response.status_code}")
    except Exception as e:
        print(f"❌ Error searching places: {e}")
    
    return []

def extract_price_from_text(text):
    """
    Extract price information from description text.
    Returns estimated price in KRW or None.
    """
    import re
    
    if not text:
        return None
    
    # Pattern 1: "만원" format (e.g., "2만원", "3만5천원")
    man_pattern = r'(\d+)만\s*(\d+)?천?원'
    match = re.search(man_pattern, text)
    if match:
        man = int(match.group(1)) * 10000
        chun = int(match.group(2)) * 1000 if match.group(2) else 0
        return man + chun
    
    # Pattern 2: Simple "만원" (e.g., "2만원")
    simple_man_pattern = r'(\d+)만원'
    match = re.search(simple_man_pattern, text)
    if match:
        return int(match.group(1)) * 10000
    
    # Pattern 3: "천원" format (e.g., "8천원", "15000원")
    chun_pattern = r'(\d+)천원'
    match = re.search(chun_pattern, text)
    if match:
        return int(match.group(1)) * 1000
    
    # Pattern 4: Direct number with "원" (e.g., "15000원")
    won_pattern = r'(\d{4,})원'
    match = re.search(won_pattern, text)
    if match:
        return int(match.group(1))
    
    # Pattern 5: Price range (e.g., "1만~2만원") - take average
    range_pattern = r'(\d+)만?\s*~\s*(\d+)만원'
    match = re.search(range_pattern, text)
    if match:
        low = int(match.group(1)) * 10000
        high = int(match.group(2)) * 10000
        return (low + high) // 2
    
    return None
