"""
Culture Facilities API Client
Provides access to Korean cultural facilities data
Based on: 문화시설조회서비스 API Guide
"""
import os
import requests
import xmltodict
from dotenv import load_dotenv

load_dotenv()

class CultureFacilitiesAPI:
    """Client for Culture Facilities API (문화시설조회서비스)
    
    API Endpoints:
    - /cularts: 공연장 정보목록조회
    - /gallery: 미술관 정보목록조회
    - /museum: 박물관 정보목록조회
    - /hall: 문화/복지시군구회관 정보목록조회
    - /library: 도서관 정보목록조회
    - /detail: 문화시설 상세정보조회
    """
    
    BASE_URL = "https://apis.data.go.kr/B553457/nopenapi/rest/cultureartspaces"
    
    def __init__(self):
        self.api_key = os.getenv("CULTURE_API_KEY")
        if not self.api_key:
            print("⚠️ CULTURE_API_KEY not found in environment variables")
    
    def _search_facilities(self, endpoint, keyword=None, gps_bounds=None, num_rows=20, page_no=1):
        """
        Base method for searching facilities
        
        Args:
            endpoint: API endpoint (cularts, gallery, museum, hall, library)
            keyword: Search keyword
            gps_bounds: Dict with gpsxfrom, gpsyfrom, gpsxto, gpsyto (lng/lat bounds)
            num_rows: Number of results per page
            page_no: Page number
        
        Returns:
            List of facility dictionaries
        """
        if not self.api_key:
            print(f"❌ Cannot search {endpoint}: API key missing")
            return []
        
        params = {
            "serviceKey": self.api_key,
            "numOfRows": num_rows,
            "pageNo": page_no
        }
        
        if keyword:
            params["keyword"] = keyword
        
        # GPS range search
        if gps_bounds:
            params["gpsxfrom"] = gps_bounds.get("gpsxfrom")  # Longitude lower bound
            params["gpsyfrom"] = gps_bounds.get("gpsyfrom")  # Latitude lower bound
            params["gpsxto"] = gps_bounds.get("gpsxto")      # Longitude upper bound
            params["gpsyto"] = gps_bounds.get("gpsyto")      # Latitude upper bound
        
        try:
            url = f"{self.BASE_URL}/{endpoint}"
            print(f"🏛️ Culture Facilities API Request: {url}")
            print(f"🏛️ Parameters: keyword={keyword}, gps_bounds={gps_bounds}")
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                facilities = self._parse_xml_response(response.text)
                print(f"🏛️ Found {len(facilities)} facilities from {endpoint}")
                return facilities
            else:
                print(f"❌ Culture Facilities API error: {response.status_code}")
                print(f"❌ Response: {response.text[:500]}")
                return []
                
        except Exception as e:
            print(f"❌ Error fetching facilities from {endpoint}: {e}")
            return []
    
    def search_theaters(self, keyword=None, gps_bounds=None, num_rows=20):
        """Search for theaters/performance halls (공연장)"""
        return self._search_facilities("cularts", keyword, gps_bounds, num_rows)
    
    def search_galleries(self, keyword=None, gps_bounds=None, num_rows=20):
        """Search for art galleries (미술관)"""
        return self._search_facilities("gallery", keyword, gps_bounds, num_rows)
    
    def search_museums(self, keyword=None, gps_bounds=None, num_rows=20):
        """Search for museums (박물관)"""
        return self._search_facilities("museum", keyword, gps_bounds, num_rows)
    
    def search_halls(self, keyword=None, gps_bounds=None, num_rows=20):
        """Search for cultural halls (문화/복지시군구회관)"""
        return self._search_facilities("hall", keyword, gps_bounds, num_rows)
    
    def search_libraries(self, keyword=None, gps_bounds=None, num_rows=20):
        """Search for libraries (도서관)"""
        return self._search_facilities("library", keyword, gps_bounds, num_rows)
    
    def get_facility_detail(self, seq):
        """
        Get detailed information about a cultural facility
        
        Args:
            seq: Facility sequence number (일련번호)
        
        Returns:
            Facility detail dictionary or None
        """
        if not self.api_key:
            print("❌ Cannot get facility detail: API key missing")
            return None
        
        params = {
            "serviceKey": self.api_key,
            "seq": seq
        }
        
        try:
            url = f"{self.BASE_URL}/detail"
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                facilities = self._parse_xml_response(response.text)
                return facilities[0] if facilities else None
            else:
                print(f"❌ Facility detail error: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error fetching facility detail: {e}")
            return None
    
    def search_nearby(self, lng, lat, radius_km=2, facility_type="gallery"):
        """
        Search for facilities near a location
        
        Args:
            lng: Longitude (경도)
            lat: Latitude (위도)
            radius_km: Search radius in kilometers
            facility_type: Type of facility (gallery, museum, theater, hall, library)
        
        Returns:
            List of facility dictionaries
        """
        # Calculate GPS bounds from center point and radius
        # Approximate: 1 degree latitude ≈ 111km, 1 degree longitude ≈ 88km at 37°N
        lat_delta = radius_km / 111.0
        lng_delta = radius_km / 88.0
        
        gps_bounds = {
            "gpsxfrom": lng - lng_delta,
            "gpsyfrom": lat - lat_delta,
            "gpsxto": lng + lng_delta,
            "gpsyto": lat + lat_delta
        }
        
        search_methods = {
            "gallery": self.search_galleries,
            "museum": self.search_museums,
            "theater": self.search_theaters,
            "hall": self.search_halls,
            "library": self.search_libraries
        }
        
        search_method = search_methods.get(facility_type, self.search_galleries)
        return search_method(gps_bounds=gps_bounds)
    
    def _parse_xml_response(self, xml_text):
        """Parse XML response to Python dict"""
        try:
            data = xmltodict.parse(xml_text)
            
            # Check for errors
            header = data.get("response", {}).get("header", {})
            result_code = header.get("resultCode", "")
            
            if result_code != "00":
                result_msg = header.get("resultMsg", "Unknown error")
                print(f"⚠️ Culture Facilities API error: {result_msg} (code: {result_code})")
                return []
            
            # Extract items from response
            body = data.get("response", {}).get("body", {})
            items = body.get("items", {})
            
            if not items:
                return []
            
            item_list = items.get("item", [])
            
            # Handle single item (not in list)
            if isinstance(item_list, dict):
                item_list = [item_list]
            
            return item_list if isinstance(item_list, list) else []
            
        except Exception as e:
            print(f"❌ Error parsing facilities XML response: {e}")
            return []


# Convenience function
def search_cultural_facilities_near(lng, lat, facility_types=None, radius_km=2):
    """
    Search for all types of cultural facilities near a location
    
    Args:
        lng: Longitude
        lat: Latitude
        facility_types: List of types to search (default: all)
        radius_km: Search radius
    
    Returns:
        Dict mapping facility type to list of results
    """
    api = CultureFacilitiesAPI()
    
    if facility_types is None:
        facility_types = ["gallery", "museum", "theater"]
    
    results = {}
    for facility_type in facility_types:
        results[facility_type] = api.search_nearby(lng, lat, radius_km, facility_type)
    
    return results
