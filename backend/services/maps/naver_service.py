import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

# Naver Developers Keys (for Search API)
SEARCH_CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
SEARCH_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")

# Naver Cloud Platform Keys (for Maps, Geocoding, Directions)
NCP_CLIENT_ID = os.getenv("VITE_NAVER_CLIENT_ID")
NCP_CLIENT_SECRET = os.getenv("VITE_NAVER_CLIENT_SECRET")

def get_ncp_headers():
    """
    Returns headers for Naver Cloud Platform API calls.
    Note: Header names must be lowercase for NCP APIs.
    """
    return {
        "x-ncp-apigw-api-key-id": NCP_CLIENT_ID,
        "x-ncp-apigw-api-key": NCP_CLIENT_SECRET
    }

def verify_place_with_naver(place_name: str):
    """
    Verifies a place using Naver Search API and extracts coordinates.
    Returns place info with converted coordinates (WGS84).
    """
    if not SEARCH_CLIENT_ID or not SEARCH_CLIENT_SECRET:
        print("⚠️ Naver Search API keys missing")
        return None

    url = "https://openapi.naver.com/v1/search/local.json"
    headers = {
        "X-Naver-Client-Id": SEARCH_CLIENT_ID,
        "X-Naver-Client-Secret": SEARCH_CLIENT_SECRET
    }
    params = {
        "query": place_name,
        "display": 1,
        "sort": "random"
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"DEBUG: Naver Search API Response {response.status_code}: {json.dumps(data, ensure_ascii=False)[:200]}")
            
            if data.get("items") and len(data["items"]) > 0:
                item = data["items"][0]
                
                # Extract coordinates from mapx, mapy (Katec coordinates)
                # Convert Katec to WGS84 (approximate conversion)
                mapx = int(item.get("mapx", 0))
                mapy = int(item.get("mapy", 0))
                
                if mapx and mapy:
                    # Katec to WGS84 conversion (simplified)
                    lng = mapx / 10000000.0
                    lat = mapy / 10000000.0
                    
                    return {
                        "name": item.get("title", "").replace("<b>", "").replace("</b>", ""),
                        "address": item.get("address", ""),
                        "roadAddress": item.get("roadAddress", ""),
                        "category": item.get("category", ""),
                        "lng": lng,
                        "lat": lat
                    }
                else:
                    print(f"⚠️ No coordinates found for: {place_name}")
            else:
                print(f"⚠️ No results found for: {place_name}")
        elif response.status_code == 429:
            print(f"⚠️ Rate limit exceeded for Naver Search API")
        else:
            print(f"⚠️ Naver Search API error: {response.status_code}")
    except requests.exceptions.Timeout:
        print(f"⏱️ Timeout while verifying place: {place_name}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error verifying with Naver: {e}")
    except Exception as e:
        print(f"❌ Unexpected error verifying with Naver: {e}")
    
    return None

def geocode_address(address: str):
    """
    Converts an address to coordinates (lng, lat) using Naver Geocoding API.
    """
    if not NCP_CLIENT_ID or not NCP_CLIENT_SECRET:
        print("⚠️ Naver Cloud Platform API keys missing")
        return None

    url = "https://maps.apigw.ntruss.com/map-geocode/v2/geocode"
    headers = get_ncp_headers()
    params = {"query": address}

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get("addresses") and len(data["addresses"]) > 0:
                item = data["addresses"][0]
                return float(item["x"]), float(item["y"])  # lng, lat
        else:
            print(f"⚠️ Geocoding API error: {response.status_code}")
    except requests.exceptions.Timeout:
        print(f"⏱️ Timeout while geocoding address: {address}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error geocoding address: {e}")
    except Exception as e:
        print(f"❌ Unexpected error geocoding address: {e}")
    
    return None

def get_directions(start_coords, end_coords, waypoints=None, option="traoptimal"):
    """
    Gets directions using Naver Directions 5 API with traffic info.
    start_coords: "lng,lat" string
    end_coords: "lng,lat" string
    waypoints: "lng,lat|lng,lat" string (optional, max 5)
    option: traoptimal (default) | trafast | tracomfort | traavoidtoll
    
    Returns: {
        "path": [[lng, lat], ...],  # Actual road coordinates
        "distance": int,             # meters
        "duration": int,             # milliseconds
        "sections": [{               # Traffic info per road section
            "name": str,
            "congestion": int,       # 0:none, 1:smooth, 2:slow, 3:congested
            "speed": int,
            "distance": int,
            "pointIndex": int,
            "pointCount": int
        }],
        "guides": [{                 # Turn-by-turn navigation
            "pointIndex": int,
            "type": int,
            "instructions": str,
            "distance": int,
            "duration": int
        }],
        "summary": {
            "tollFare": int,
            "taxiFare": int,
            "fuelPrice": int
        }
    }
    """
    if not NCP_CLIENT_ID or not NCP_CLIENT_SECRET:
        print("⚠️ Naver Cloud Platform API keys missing")
        return None
        
    url = "https://maps.apigw.ntruss.com/map-direction/v1/driving"
    headers = get_ncp_headers()
    
    params = {
        "start": start_coords,
        "goal": end_coords,
        "option": option
    }
    
    if waypoints:
        params["waypoints"] = waypoints

    try:
        response = requests.get(url, headers=headers, params=params, timeout=15)
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == 0 and data.get("route"):
                # Get the requested route option (e.g., traoptimal)
                route_data = data["route"].get(option)
                if route_data and len(route_data) > 0:
                    route = route_data[0]
                    
                    return {
                        "path": route.get("path", []),  # List of [lng, lat]
                        "distance": route["summary"]["distance"],
                        "duration": route["summary"]["duration"],
                        "sections": route.get("section", []),  # Traffic info
                        "guides": route.get("guide", []),      # Turn-by-turn
                        "summary": {
                            "tollFare": route["summary"].get("tollFare", 0),
                            "taxiFare": route["summary"].get("taxiFare", 0),
                            "fuelPrice": route["summary"].get("fuelPrice", 0)
                        }
                    }
                else:
                    print(f"⚠️ No route data for option: {option}")
            else:
                print(f"⚠️ Directions API returned code: {data.get('code')}, message: {data.get('message')}")
        else:
            print(f"⚠️ Directions API error: {response.status_code}")
            if response.status_code == 400:
                print(f"   Response: {response.text[:200]}")
    except requests.exceptions.Timeout:
        print(f"⏱️ Timeout while getting directions")
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error getting directions: {e}")
    except Exception as e:
        print(f"❌ Unexpected error getting directions: {e}")
        
    return None
