import os
import requests
from dotenv import load_dotenv

load_dotenv()

KAKAO_REST_API_KEY = os.getenv("KAKAO_REST_API_KEY")

def kakao_geocode(address: str):
    """
    Convert address to coordinates using Kakao Local API.
    Returns: (lng, lat) tuple or None
    """
    if not KAKAO_REST_API_KEY:
        print("⚠️ Kakao REST API key missing")
        return None
    
    url = "https://dapi.kakao.com/v2/local/search/address.json"
    headers = {"Authorization": f"KakaoAK {KAKAO_REST_API_KEY}"}
    params = {"query": address}
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get("documents") and len(data["documents"]) > 0:
                doc = data["documents"][0]
                lng = float(doc["x"])
                lat = float(doc["y"])
                print(f"✅ Kakao Geocoding: {address} → ({lng}, {lat})")
                return (lng, lat)
            else:
                print(f"⚠️ No geocoding results for: {address}")
        else:
            print(f"⚠️ Kakao Geocoding API error: {response.status_code}")
    except requests.exceptions.Timeout:
        print(f"⏱️ Timeout while geocoding: {address}")
    except Exception as e:
        print(f"❌ Error in Kakao geocoding: {e}")
    
    return None

def kakao_directions(start_lng, start_lat, end_lng, end_lat):
    """
    Get driving directions using Kakao Mobility API.
    Returns: route data with path coordinates, distance, duration
    """
    if not KAKAO_REST_API_KEY:
        print("⚠️ Kakao REST API key missing")
        return None
    
    url = "https://apis-navi.kakaomobility.com/v1/directions"
    headers = {
        "Authorization": f"KakaoAK {KAKAO_REST_API_KEY}",
        "Content-Type": "application/json"
    }
    params = {
        "origin": f"{start_lng},{start_lat}",
        "destination": f"{end_lng},{end_lat}",
        "priority": "RECOMMEND"  # RECOMMEND, TIME, DISTANCE
    }
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=15)
        if response.status_code == 200:
            data = response.json()
            if data.get("routes") and len(data["routes"]) > 0:
                route = data["routes"][0]
                sections = route.get("sections", [])
                
                if sections:
                    # Extract path coordinates from all sections
                    path_coords = []
                    total_distance = 0
                    total_duration = 0
                    
                    for section in sections:
                        total_distance += section.get("distance", 0)
                        total_duration += section.get("duration", 0)
                        
                        # Extract road coordinates
                        for road in section.get("roads", []):
                            vertexes = road.get("vertexes", [])
                            # vertexes is [lng1, lat1, lng2, lat2, ...]
                            for i in range(0, len(vertexes), 2):
                                if i + 1 < len(vertexes):
                                    path_coords.append([vertexes[i], vertexes[i + 1]])
                    
                    print(f"✅ Kakao Directions: {total_distance}m, {total_duration}s, {len(path_coords)} points")
                    
                    return {
                        "path": path_coords,  # [[lng, lat], ...]
                        "distance": total_distance,  # meters
                        "duration": total_duration,  # seconds
                        "summary": route.get("summary", {})
                    }
            else:
                print(f"⚠️ No routes found")
        else:
            print(f"⚠️ Kakao Directions API error: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
    except requests.exceptions.Timeout:
        print(f"⏱️ Timeout while getting directions")
    except Exception as e:
        print(f"❌ Error in Kakao directions: {e}")
    
    return None


def kakao_walk_directions(start_lng, start_lat, end_lng, end_lat):
    """
    Get walking directions using Kakao Mobility API.
    Returns: route data with path coordinates, distance, duration
    """
    if not KAKAO_REST_API_KEY:
        print("⚠️ Kakao REST API key missing")
        return None
    
    url = "https://apis-navi.kakaomobility.com/v1/directions"
    headers = {
        "Authorization": f"KakaoAK {KAKAO_REST_API_KEY}",
        "Content-Type": "application/json"
    }
    params = {
        "origin": f"{start_lng},{start_lat}",
        "destination": f"{end_lng},{end_lat}",
        "priority": "DISTANCE",  # Shorter distance for walking
        "car_type": 7  # Smallest vehicle for more walkable routes
    }
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=15)
        if response.status_code == 200:
            data = response.json()
            if data.get("routes") and len(data["routes"]) > 0:
                route = data["routes"][0]
                sections = route.get("sections", [])
                
                if sections:
                    path_coords = []
                    total_distance = 0
                    total_duration = 0
                    
                    for section in sections:
                        total_distance += section.get("distance", 0)
                        total_duration += section.get("duration", 0)
                        
                        for road in section.get("roads", []):
                            vertexes = road.get("vertexes", [])
                            for i in range(0, len(vertexes), 2):
                                if i + 1 < len(vertexes):
                                    path_coords.append([vertexes[i], vertexes[i + 1]])
                    
                    # Adjust duration for walking (assuming 4km/h walking speed)
                    # Car duration is in seconds, convert distance to walking time
                    walking_duration = int((total_distance / 1000) / 4 * 3600)  # hours to seconds
                    
                    print(f"🚶 Kakao Walk Directions: {total_distance}m, {walking_duration}s, {len(path_coords)} points")
                    
                    return {
                        "path": path_coords,
                        "distance": total_distance,
                        "duration": walking_duration,
                        "mode": "walk",
                        "summary": route.get("summary", {})
                    }
            else:
                print(f"⚠️ No walking routes found")
        else:
            print(f"⚠️ Kakao Walk Directions API error: {response.status_code}")
    except requests.exceptions.Timeout:
        print(f"⏱️ Timeout while getting walking directions")
    except Exception as e:
        print(f"❌ Error in Kakao walking directions: {e}")
    
    return None


def calculate_straight_line_route(start_lng, start_lat, end_lng, end_lat):
    """
    Calculate straight line route for transit (since Kakao doesn't provide transit API).
    Returns estimated transit time based on distance.
    """
    import math
    
    # Calculate distance using Haversine formula
    R = 6371000  # Earth radius in meters
    
    lat1_rad = math.radians(start_lat)
    lat2_rad = math.radians(end_lat)
    delta_lat = math.radians(end_lat - start_lat)
    delta_lng = math.radians(end_lng - start_lng)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lng/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    distance = R * c
    
    # Estimate transit time (assuming average 20km/h including wait time)
    duration = int((distance / 1000) / 20 * 3600)  # seconds
    
    # Create simple path with just start and end points
    path = [
        [start_lng, start_lat],
        [end_lng, end_lat]
    ]
    
    print(f"🚇 Transit (straight line): {distance:.0f}m, {duration}s")
    
    return {
        "path": path,
        "distance": int(distance),
        "duration": duration,
        "mode": "transit",
        "summary": {}
    }


def get_directions_by_mode(start_lng, start_lat, end_lng, end_lat, mode="차량"):
    """
    Unified routing function that returns directions based on transport mode.
    
    Args:
        mode: "도보", "차량", "대중교통"
    
    Returns: route data with path, distance, duration, mode
    """
    if mode == "도보":
        result = kakao_walk_directions(start_lng, start_lat, end_lng, end_lat)
        if result:
            result["mode"] = "walk"
            return result
        # Fallback to straight line if walk API fails
        return calculate_straight_line_route(start_lng, start_lat, end_lng, end_lat)
    
    elif mode == "차량":
        result = kakao_directions(start_lng, start_lat, end_lng, end_lat)
        if result:
            result["mode"] = "car"
            return result
        return None
    
    else:  # 대중교통
        return calculate_straight_line_route(start_lng, start_lat, end_lng, end_lat)
