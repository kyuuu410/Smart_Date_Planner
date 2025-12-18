"""
Culture API Router
Provides endpoints for cultural events and facilities
"""
from fastapi import APIRouter, Query
from typing import Optional
from services.culture.culture_api import (
    CulturePortalAPI, 
    get_location_info, 
    get_realm_code,
    REALM_CODES
)

router = APIRouter()

@router.get("/events")
async def get_culture_events(
    sido: str = Query(..., description="City/Province (시/도)"),
    sigungu: Optional[str] = Query(None, description="District (시군구)"),
    lat: Optional[float] = Query(None, description="Latitude for nearby search"),
    lng: Optional[float] = Query(None, description="Longitude for nearby search"),
    radius: Optional[float] = Query(3.0, description="Search radius in km"),
    from_date: Optional[str] = Query(None, description="Start date (YYYYMMDD)"),
    to_date: Optional[str] = Query(None, description="End date (YYYYMMDD)"),
    category: Optional[str] = Query(None, description="Category (전시, 콘서트, etc.)"),
    num_rows: int = Query(10, description="Number of results")
):
    """
    Search for cultural events by region or coordinates
    """
    api = CulturePortalAPI()
    
    # If category is specified, search by realm
    if category:
        realm_code = get_realm_code(category)
        if realm_code:
            events = api.search_events_by_realm(
                realm_code=realm_code,
                sido=sido,
                from_date=from_date,
                to_date=to_date,
                num_rows=num_rows
            )
        else:
            events = api.search_events_by_region(
                sido=sido,
                sigungu=sigungu,
                from_date=from_date,
                to_date=to_date,
                num_rows=num_rows
            )
    else:
        events = api.search_events_by_region(
            sido=sido,
            sigungu=sigungu,
            from_date=from_date,
            to_date=to_date,
            num_rows=num_rows
        )
    
    # Format response
    formatted_events = []
    for event in events:
        formatted_events.append({
            "seq": event.get("seq"),
            "title": event.get("title", ""),
            "place": event.get("place", ""),
            "startDate": event.get("startDate", ""),
            "endDate": event.get("endDate", ""),
            "realmName": event.get("realmName", ""),
            "area": event.get("area", ""),
            "sigungu": event.get("sigungu", ""),
            "thumbnail": event.get("thumbnail", ""),
            "gpsX": float(event.get("gpsX", 0)) if event.get("gpsX") else None,
            "gpsY": float(event.get("gpsY", 0)) if event.get("gpsY") else None,
        })
    
    return {"events": formatted_events, "total": len(formatted_events)}


@router.get("/today")
async def get_today_events(
    sido: str = Query("서울", description="City/Province"),
    num_rows: int = Query(10, description="Number of results")
):
    """
    Get cultural events happening today in the specified region
    """
    from datetime import datetime
    
    api = CulturePortalAPI()
    today = datetime.now().strftime("%Y%m%d")
    
    # Search for events happening today (serviceTp=A for 공연/전시)
    events = api.search_events_by_region(
        sido=sido,
        from_date=today,
        to_date=today,
        service_type="A",
        num_rows=num_rows
    )
    
    # If no events today, get upcoming events
    if not events:
        from datetime import timedelta
        next_week = (datetime.now() + timedelta(days=7)).strftime("%Y%m%d")
        events = api.search_events_by_region(
            sido=sido,
            from_date=today,
            to_date=next_week,
            service_type="A",
            num_rows=num_rows
        )
    
    formatted_events = []
    for event in events:
        formatted_events.append({
            "seq": event.get("seq"),
            "title": event.get("title", ""),
            "place": event.get("place", ""),
            "startDate": event.get("startDate", ""),
            "endDate": event.get("endDate", ""),
            "realmName": event.get("realmName", ""),
            "thumbnail": event.get("thumbnail", ""),
            "gpsX": float(event.get("gpsX", 0)) if event.get("gpsX") else None,
            "gpsY": float(event.get("gpsY", 0)) if event.get("gpsY") else None,
        })
    
    return {"events": formatted_events, "total": len(formatted_events)}


@router.get("/nearby")
async def get_nearby_events(
    lat: float = Query(..., description="Latitude"),
    lng: float = Query(..., description="Longitude"),
    radius: float = Query(3.0, description="Search radius in km"),
    num_rows: int = Query(5, description="Number of results")
):
    """
    Get cultural events near a specific location
    """
    from datetime import datetime, timedelta
    
    api = CulturePortalAPI()
    today = datetime.now().strftime("%Y%m%d")
    next_month = (datetime.now() + timedelta(days=30)).strftime("%Y%m%d")
    
    # Calculate GPS bounds
    lat_delta = radius / 111.0  # 1 degree ≈ 111km
    lng_delta = radius / 88.0   # 1 degree ≈ 88km at 37°N
    
    # Unfortunately, the Culture API doesn't support GPS bounding box for area2
    # So we'll search by sido and filter by distance
    
    # Determine sido from coordinates (rough mapping for Seoul area)
    sido = "서울"  # Default
    if lat < 37.4:
        sido = "경기"
    elif lng > 127.5:
        sido = "경기"
    
    events = api.search_events_by_region(
        sido=sido,
        from_date=today,
        to_date=next_month,
        service_type="A",
        num_rows=50  # Get more to filter
    )
    
    # Filter by distance
    def calculate_distance(lat1, lng1, lat2, lng2):
        """Calculate approximate distance in km"""
        import math
        lat_diff = (lat2 - lat1) * 111
        lng_diff = (lng2 - lng1) * 88
        return math.sqrt(lat_diff**2 + lng_diff**2)
    
    nearby_events = []
    for event in events:
        event_lat = float(event.get("gpsY", 0)) if event.get("gpsY") else None
        event_lng = float(event.get("gpsX", 0)) if event.get("gpsX") else None
        
        if event_lat and event_lng:
            distance = calculate_distance(lat, lng, event_lat, event_lng)
            if distance <= radius:
                nearby_events.append({
                    "seq": event.get("seq"),
                    "title": event.get("title", ""),
                    "place": event.get("place", ""),
                    "startDate": event.get("startDate", ""),
                    "endDate": event.get("endDate", ""),
                    "realmName": event.get("realmName", ""),
                    "thumbnail": event.get("thumbnail", ""),
                    "gpsX": event_lng,
                    "gpsY": event_lat,
                    "distance": round(distance, 2)
                })
        
        if len(nearby_events) >= num_rows:
            break
    
    # Sort by distance
    nearby_events.sort(key=lambda x: x.get("distance", 999))
    
    return {"events": nearby_events[:num_rows], "total": len(nearby_events)}


@router.get("/categories")
async def get_categories():
    """
    Get available culture categories and their codes
    """
    return {
        "categories": [
            {"name": "전시", "code": "D000", "emoji": "🎨"},
            {"name": "연극", "code": "A000", "emoji": "🎭"},
            {"name": "음악/콘서트", "code": "B000", "emoji": "🎵"},
            {"name": "뮤지컬/오페라", "code": "B003", "emoji": "🎼"},
            {"name": "무용/발레", "code": "C000", "emoji": "💃"},
            {"name": "행사/축제", "code": "F000", "emoji": "🎉"},
            {"name": "교육/체험", "code": "G000", "emoji": "📚"},
        ]
    }
