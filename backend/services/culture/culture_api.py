"""
Culture Portal API Client
Provides access to Korean cultural events and exhibitions data
Based on: 한눈에보는문화정보조회서비스 API Guide
"""
import os
import requests
import xmltodict
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

class CulturePortalAPI:
    """Client for Culture Portal API (문화포털 API)
    
    API Endpoints:
    - /cultrueinfo/area2: 지역별 문화정보 목록조회
    - /cultrueinfo/realm2: 분야별 문화정보 목록조회
    - /cultrueinfo/detail2: 문화정보 상세정보조회
    """
    
    BASE_URL = "https://apis.data.go.kr/B553457/cultureinfo"
    
    def __init__(self):
        self.api_key = os.getenv("CULTURE_API_KEY")
        if not self.api_key:
            print("⚠️ CULTURE_API_KEY not found in environment variables")
    
    def search_events_by_region(self, sido, sigungu=None, from_date=None, to_date=None, 
                                 service_type="A", num_rows=20, page_no=1):
        """
        Search cultural events by region (지역별 문화정보 목록조회)
        
        Args:
            sido: City/Province (e.g., "서울", "부산")
            sigungu: District (e.g., "강남구", "동래구")
            from_date: Start date in YYYYMMDD format
            to_date: End date in YYYYMMDD format
            service_type: A(공연/전시), B(행사/축제), C(교육/체험)
            num_rows: Number of results to return
            page_no: Page number
        
        Returns:
            List of event dictionaries
        """
        if not self.api_key:
            print("❌ Cannot search events: API key missing")
            return []
        
        # Default: search for next 30 days
        if not from_date:
            from_date = datetime.now().strftime("%Y%m%d")
        if not to_date:
            to_date = (datetime.now() + timedelta(days=30)).strftime("%Y%m%d")
        
        params = {
            "serviceKey": self.api_key,
            "sido": sido,
            "from": from_date,
            "to": to_date,
            "serviceTp": service_type,  # A: 공연/전시, B: 행사/축제, C: 교육/체험
            "numOfRows": num_rows,
            "pageNo": page_no
        }
        
        if sigungu:
            params["sigungu"] = sigungu
        
        try:
            url = f"{self.BASE_URL}/area2"
            print(f"🔍 Culture API Request URL: {url}")
            print(f"🔍 Parameters: sido={sido}, from={from_date}, to={to_date}, serviceTp={service_type}")
            
            response = requests.get(url, params=params, timeout=10)
            
            print(f"🔍 Response Status: {response.status_code}")
            
            if response.status_code == 200:
                events = self._parse_xml_response(response.text)
                print(f"🎭 Found {len(events)} cultural events in {sido}")
                return events
            else:
                print(f"❌ Culture API error: {response.status_code}")
                print(f"❌ Response: {response.text[:500]}")
                return []
                
        except Exception as e:
            print(f"❌ Error fetching cultural events: {e}")
            return []
    
    def search_events_by_realm(self, realm_code, sido=None, from_date=None, to_date=None,
                                num_rows=20, page_no=1):
        """
        Search cultural events by category (분야별 문화정보 목록조회)
        
        Args:
            realm_code: Category code
                - A000: 연극
                - B000: 음악/콘서트
                - B002: 국악
                - B003: 뮤지컬/오페라
                - C000: 무용/발레
                - D000: 전시
                - E000: 아동/가족
                - F000: 행사/축제
                - G000: 교육/체험
            sido: City/Province (optional)
            from_date: Start date in YYYYMMDD format
            to_date: End date in YYYYMMDD format
            num_rows: Number of results to return
            page_no: Page number
        
        Returns:
            List of event dictionaries
        """
        if not self.api_key:
            print("❌ Cannot search events: API key missing")
            return []
        
        # Default: search for next 30 days
        if not from_date:
            from_date = datetime.now().strftime("%Y%m%d")
        if not to_date:
            to_date = (datetime.now() + timedelta(days=30)).strftime("%Y%m%d")
        
        params = {
            "serviceKey": self.api_key,
            "realmCode": realm_code,
            "from": from_date,
            "to": to_date,
            "numOfRows": num_rows,
            "pageNo": page_no
        }
        
        if sido:
            params["sido"] = sido
        
        try:
            url = f"{self.BASE_URL}/realm2"
            print(f"🔍 Culture API (by realm) Request URL: {url}")
            print(f"🔍 Parameters: realmCode={realm_code}, sido={sido}")
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                events = self._parse_xml_response(response.text)
                print(f"🎭 Found {len(events)} events for realm {realm_code}")
                return events
            else:
                print(f"❌ Culture API error: {response.status_code}")
                print(f"❌ Response: {response.text[:500]}")
                return []
                
        except Exception as e:
            print(f"❌ Error fetching cultural events by realm: {e}")
            return []
    
    def get_event_detail(self, seq):
        """
        Get detailed information about a cultural event (문화정보 상세정보조회)
        
        Args:
            seq: Event sequence number (일련번호)
        
        Returns:
            Event detail dictionary or None
        """
        if not self.api_key:
            print("❌ Cannot get event detail: API key missing")
            return None
        
        params = {
            "serviceKey": self.api_key,
            "seq": seq
        }
        
        try:
            url = f"{self.BASE_URL}/detail2"
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                events = self._parse_xml_response(response.text)
                return events[0] if events else None
            else:
                print(f"❌ Culture API detail error: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error fetching event detail: {e}")
            return None

    def _parse_xml_response(self, xml_text):
        """Parse XML response to Python dict"""
        try:
            data = xmltodict.parse(xml_text)
            
            # Check for errors
            header = data.get("response", {}).get("header", {})
            result_code = header.get("resultCode", "")
            
            if result_code != "00":
                result_msg = header.get("resultMsg", "Unknown error")
                print(f"⚠️ Culture API returned error: {result_msg} (code: {result_code})")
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
            print(f"❌ Error parsing XML response: {e}")
            return []


# Realm codes for easy reference
REALM_CODES = {
    "연극": "A000",
    "음악": "B000",
    "콘서트": "B000",
    "국악": "B002",
    "뮤지컬": "B003",
    "오페라": "B003",
    "무용": "C000",
    "발레": "C000",
    "전시": "D000",
    "전시회": "D000",
    "아동": "E000",
    "가족": "E000",
    "행사": "F000",
    "축제": "F000",
    "교육": "G000",
    "체험": "G000",
}

# Location mapping for common area names to official sido/sigungu
LOCATION_MAPPING = {
    # Seoul areas
    "강남": {"sido": "서울", "sigungu": "강남구"},
    "홍대": {"sido": "서울", "sigungu": "마포구"},
    "잠실": {"sido": "서울", "sigungu": "송파구"},
    "노량진": {"sido": "서울", "sigungu": "동작구"},
    "신촌": {"sido": "서울", "sigungu": "서대문구"},
    "이태원": {"sido": "서울", "sigungu": "용산구"},
    "명동": {"sido": "서울", "sigungu": "중구"},
    "종로": {"sido": "서울", "sigungu": "종로구"},
    "건대": {"sido": "서울", "sigungu": "광진구"},
    "성수": {"sido": "서울", "sigungu": "성동구"},
    "성수동": {"sido": "서울", "sigungu": "성동구"},
    "연남": {"sido": "서울", "sigungu": "마포구"},
    "연남동": {"sido": "서울", "sigungu": "마포구"},
    "서울": {"sido": "서울"},
    
    # Busan areas
    "해운대": {"sido": "부산", "sigungu": "해운대구"},
    "광안리": {"sido": "부산", "sigungu": "수영구"},
    "서면": {"sido": "부산", "sigungu": "부산진구"},
    "부산": {"sido": "부산"},
    
    # Other major cities
    "인천": {"sido": "인천"},
    "대구": {"sido": "대구"},
    "대전": {"sido": "대전"},
    "광주": {"sido": "광주"},
    "울산": {"sido": "울산"},
    "세종": {"sido": "세종"},
}


def get_location_info(location: str):
    """
    Get sido/sigungu information for a location
    
    Args:
        location: Location name (e.g., "강남", "홍대")
    
    Returns:
        Dict with sido and optionally sigungu
    """
    # Direct match
    if location in LOCATION_MAPPING:
        return LOCATION_MAPPING[location]
    
    # Try to find partial match
    for key, value in LOCATION_MAPPING.items():
        if key in location or location in key:
            return value
    
    # Default: use location as sido
    return {"sido": location}


def get_realm_code(activity: str):
    """
    Get realm code for an activity type
    
    Args:
        activity: Activity name (e.g., "전시회", "콘서트")
    
    Returns:
        Realm code string or None
    """
    # Direct match
    if activity in REALM_CODES:
        return REALM_CODES[activity]
    
    # Try partial match
    for key, code in REALM_CODES.items():
        if key in activity or activity in key:
            return code
    
    return None
