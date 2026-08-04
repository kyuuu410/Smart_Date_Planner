import google.generativeai as genai
import os
import json
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from models import CourseRequest

# Configure Gemini
# Note: Ensure GEMINI_API_KEY is set in .env
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

async def generate_course_gemini(request):
    """
    Generate a date course using Gemini AI with real place search.
    """
    if not GEMINI_API_KEY:
        raise Exception("GEMINI_API_KEY is not set in environment variables.")

    model = genai.GenerativeModel('gemini-2.0-flash') # Using available model

    # Map activity to search keywords
    activity_map = {
        "영화": "영화관",
        "전시회": "전시회/갤러리",
        "공원산책": "공원",
        "쇼핑": "쇼핑몰",
        "노래방": "노래방",
        "방탈출": "방탈출 카페",
        "보드게임": "보드게임 카페",
        "놀이공원": "놀이공원"
    }
    
    activity_keyword = activity_map.get(request.activity, "공원")
    
    prompt = f"""
당신은 **연인들을 위한 데이트 코스 전문 큐레이터**입니다.
단순히 리뷰가 많은 곳이 아니라, 실제 커플들이 분위기와 감성을 즐길 수 있는 장소를 추천해야 합니다.

🎯 **데이트 코스 조건:**
- 지역: {request.location}
- 음식: {request.foodCategory}
- 활동: {request.activity}
- 예산: {request.budget}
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
"""



    try:
        response = model.generate_content(prompt)
        text = response.text
        
        print(f"📝 Raw Gemini response: {text[:200]}...")
        
        # Clean up markdown if present
        if "```json" in text:
            # Extract JSON from markdown code block
            start = text.find("```json") + 7
            end = text.find("```", start)
            text = text[start:end].strip()
        elif "```" in text:
            # Generic code block
            start = text.find("```") + 3
            end = text.find("```", start)
            text = text[start:end].strip()
        
        # Find JSON boundaries - handle both object and array
        text = text.strip()
        
        # If it starts with array, extract first object
        if text.startswith("["):
            json_start = text.find("{")
            json_end = text.find("}", json_start) + 1
            if json_start != -1 and json_end > json_start:
                text = text[json_start:json_end]
        else:
            # Find JSON object boundaries
            json_start = text.find("{")
            json_end = text.rfind("}") + 1
            if json_start != -1 and json_end > json_start:
                text = text[json_start:json_end]
        
        text = text.strip()
        
        print(f"🧹 Cleaned JSON: {text[:200]}...")
        
        theme_data = json.loads(text)
        
        # Now search for real places using Naver
        from services.maps.place_search import search_places_by_category
        
        # 1. Search for Restaurant (Base location)
        from services.maps.category_search import search_restaurant, search_cafe, search_activity
        
        restaurant_places = search_restaurant(
            request.location,
            theme_data.get("restaurant_category", "맛집"),
            transport_mode=request.transportMode
        )
        
        # 2. Search for Cafe (Close to Restaurant)
        ref_coords = None
        if restaurant_places:
            ref_coords = (restaurant_places[0]['lat'], restaurant_places[0]['lng'])
            
        cafe_places = search_cafe(
            request.location,
            reference_coords=ref_coords,
            transport_mode=request.transportMode
        )
        
        # 3. Search for Activity (Close to Cafe or Restaurant)
        if cafe_places:
            ref_coords = (cafe_places[0]['lat'], cafe_places[0]['lng'])
        elif restaurant_places:
            ref_coords = (restaurant_places[0]['lat'], restaurant_places[0]['lng'])
            
        activity_places = search_activity(
            request.location,
            theme_data.get("activity_category", "공원"),
            reference_coords=ref_coords,
            transport_mode=request.transportMode
        )

        
        # Build course from real search results
        steps = []
        step_id = 1
        
        # Add restaurant
        if restaurant_places:
            place = restaurant_places[0]
            
            # Try to get price from blog search
            from services.maps.blog_search import get_place_price_info
            price_info = get_place_price_info(place["name"], request.location, place.get("category", ""))
            
            estimated_price = None
            if price_info and price_info.get("price"):
                estimated_price = price_info["price"]
            elif place.get("estimatedPrice"):
                estimated_price = place["estimatedPrice"]
            
            steps.append({
                "id": step_id,
                "type": "restaurant",
                "name": place["name"],
                "description": f"{theme_data.get('restaurant_category', '맛집')} 추천",
                "category": place["category"],
                "location": place["address"],
                "time": "60분",
                "rating": 4.5,
                "lat": place["lat"],
                "lng": place["lng"],
                "estimatedPrice": estimated_price
            })
            step_id += 1
            
            # Add move step
            if cafe_places:
                steps.append({
                    "id": step_id,
                    "type": "move",
                    "mode": "walking",
                    "duration": "10분",
                    "distance": "500m",
                    "startId": step_id - 1,
                    "endId": step_id + 1
                })
                step_id += 1
        
        # Add cafe
        if cafe_places:
            place = cafe_places[0]
            
            # Try to get price from blog search
            from services.maps.blog_search import get_place_price_info
            price_info = get_place_price_info(place["name"], request.location, place.get("category", ""))
            
            estimated_price = None
            if price_info and price_info.get("price"):
                estimated_price = price_info["price"]
            elif place.get("estimatedPrice"):
                estimated_price = place["estimatedPrice"]
            
            steps.append({
                "id": step_id,
                "type": "cafe",
                "name": place["name"],
                "description": f"{theme_data.get('cafe_category', '카페')} 추천",
                "category": place["category"],
                "location": place["address"],
                "time": "45분",
                "rating": 4.5,
                "lat": place["lat"],
                "lng": place["lng"],
                "estimatedPrice": estimated_price
            })
            step_id += 1
            
            # Add move step
            if activity_places:
                steps.append({
                    "id": step_id,
                    "type": "move",
                    "mode": "walking",
                    "duration": "5분",
                    "distance": "300m",
                    "startId": step_id - 1,
                    "endId": step_id + 1
                })
                step_id += 1
        
        # Add activity
        if activity_places:
            place = activity_places[0]
            
            # Try to get price from blog search
            from services.maps.blog_search import get_place_price_info
            price_info = get_place_price_info(place["name"], request.location, place.get("category", ""))
            
            estimated_price = None
            if price_info and price_info.get("price"):
                estimated_price = price_info["price"]
            elif place.get("estimatedPrice"):
                estimated_price = place["estimatedPrice"]
            
            # Check if this is a cultural activity that should fetch event data
            cultural_activities = ["전시회", "콘서트", "공연", "뮤지컬", "연극", "연극놀이", "미술관", "박물관"]
            is_cultural = any(act in request.activity for act in cultural_activities)
            
            activity_step = {
                "id": step_id,
                "type": "activity",
                "name": place["name"],
                "description": f"{theme_data.get('activity_category', '활동')} 추천",
                "category": place["category"],
                "location": place["address"],
                "time": "60분",
                "rating": 4.5,
                "lat": place["lat"],
                "lng": place["lng"],
                "estimatedPrice": estimated_price
            }
            
            # Fetch cultural event data if applicable
            if is_cultural:
                try:
                    from services.culture.culture_api import CulturePortalAPI, get_location_info, get_realm_code
                    
                    culture_api = CulturePortalAPI()
                    location_info = get_location_info(request.location)
                    
                    # Get realm code based on activity
                    realm_code = get_realm_code(request.activity)
                    
                    if realm_code:
                        # Search by realm (category)
                        events = culture_api.search_events_by_realm(
                            realm_code=realm_code,
                            sido=location_info.get("sido"),
                            num_rows=5
                        )
                    else:
                        # Search by region with service type A (공연/전시)
                        events = culture_api.search_events_by_region(
                            sido=location_info.get("sido"),
                            sigungu=location_info.get("sigungu"),
                            service_type="A",
                            num_rows=5
                        )
                    
                    if events:
                        # Add cultural event info to activity step
                        event = events[0]
                        activity_step["is_cultural_event"] = True
                        activity_step["event_title"] = event.get("title", "")
                        activity_step["event_dates"] = f"{event.get('startDate', '')} ~ {event.get('endDate', '')}"
                        activity_step["event_place"] = event.get("place", "")
                        activity_step["event_realm"] = event.get("realmName", "")
                        
                        # Use event coordinates if available
                        if event.get("gpsX") and event.get("gpsY"):
                            activity_step["lng"] = float(event["gpsX"])
                            activity_step["lat"] = float(event["gpsY"])
                        
                        # Update name and location with event info
                        if event.get("place"):
                            activity_step["name"] = event.get("place", place["name"])
                        if event.get("title"):
                            activity_step["description"] = event.get("title", "")
                        
                        print(f"🎭 Added cultural event: {event.get('title')}")
                        
                except Exception as e:
                    print(f"⚠️ Failed to fetch cultural event data: {e}")
                    # Continue with regular activity data
            
            steps.append(activity_step)
        
        return {
            "title": theme_data.get("title", "데이트 코스"),
            "description": theme_data.get("description", ""),
            "totalTime": "약 3시간",
            "totalDistance": "1.5km",
            "cost": request.budget,
            "steps": steps
        }
        
    except Exception as e:
        print(f"Error calling Gemini: {e}")
        raise e
