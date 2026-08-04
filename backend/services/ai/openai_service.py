"""
OpenAI GPT-4o-mini Service for Date Course Generation
"""
import os
import json
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
env_path = Path(__file__).parent.parent.parent.parent / '.env'
print(f"📂 Looking for .env at: {env_path}")
print(f"📂 File exists: {env_path.exists()}")
load_dotenv(dotenv_path=env_path)

from openai import OpenAI

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from models import CourseRequest

# Configure OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
print(f"🔑 OpenAI API Key loaded: {'Yes' if OPENAI_API_KEY else 'No'}")
client = None
if OPENAI_API_KEY:
    client = OpenAI(api_key=OPENAI_API_KEY)

async def generate_course_openai(request):
    """
    Generate a date course using OpenAI GPT-4o-mini with real place search.
    """
    if not OPENAI_API_KEY or not client:
        raise Exception("OPENAI_API_KEY is not set in environment variables.")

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
    
    prompt = f"""당신은 **연인들을 위한 데이트 코스 전문 큐레이터**입니다.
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

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that responds only in valid JSON format."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            response_format={"type": "json_object"}
        )
        
        text = response.choices[0].message.content
        print(f"📝 Raw OpenAI response: {text[:200]}...")
        
        theme_data = json.loads(text)
        
        # Parse separate budgets (2인 기준)
        restaurant_budget = request.restaurantBudget
        cafe_budget = request.cafeBudget
        print(f"💰 Budget: Restaurant={restaurant_budget:,}원, Cafe={cafe_budget:,}원")
        
        # Now search for real places using Naver
        from services.maps.place_search import search_places_by_category
        from services.maps.category_search import search_restaurant, search_cafe, search_activity
        from services.maps.blog_search import get_place_price_info
        
        # Helper function to find best place for budget
        def find_best_place_for_budget(places, target_budget, place_type, location):
            """Find the best place within budget range (±10000원)"""
            if not places:
                return None
            
            candidates_with_price = []
            # Check top 3 candidates only to ensure location proximity if we searched with reference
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
                    print(f"   💵 {place['name']}: {price:,}원")
                else:
                    candidates_with_price.append((place, None))
            
            # Sort by how close to target budget
            budget_margin = 15000  # ±1.5만원 범위
            best_match = None
            
            for place, price in candidates_with_price:
                if price is None:
                    if best_match is None:
                        best_match = place  # Fallback
                    continue
                
                # Check if within budget range
                if target_budget - budget_margin <= price <= target_budget + budget_margin:
                    print(f"   ✅ Budget match: {place['name']} ({price:,}원, target: {target_budget:,}원)")
                    return place
                
                # Keep track of closest match
                if best_match is None:
                    best_match = place
            
            if best_match:
                print(f"   ⚠️ No exact budget match, using best candidate: {best_match['name']}")
            return best_match

        # 1. Search & Select Restaurant
        print(f"\n🔍 Searching for restaurants in {request.location}...")
        restaurant_places = search_restaurant(
            request.location,
            theme_data.get("restaurant_category", "맛집"),
            transport_mode=request.transportMode
        )
        
        selected_restaurant = find_best_place_for_budget(
            restaurant_places, restaurant_budget, "restaurant", request.location
        )
        
        # 2. Search & Select Cafe (Relative to SELECTED Restaurant)
        selected_cafe = None
        if selected_restaurant:
            ref_coords = (selected_restaurant['lat'], selected_restaurant['lng'])
            print(f"\n🔍 Searching for cafes near {selected_restaurant['name']}...")
            
            cafe_places = search_cafe(
                request.location,
                reference_coords=ref_coords,
                transport_mode=request.transportMode
            )
            
            selected_cafe = find_best_place_for_budget(
                cafe_places, cafe_budget, "cafe", request.location
            )
        else:
            # Fallback if no restaurant found (unlikely)
            print("⚠️ No restaurant found, searching cafes generally...")
            cafe_places = search_cafe(request.location, transport_mode=request.transportMode)
            selected_cafe = find_best_place_for_budget(cafe_places, cafe_budget, "cafe", request.location)
            
        # 3. Search & Select Activity (Relative to SELECTED Cafe or Restaurant)
        selected_activity = None
        ref_coords = None
        
        if selected_cafe:
            ref_coords = (selected_cafe['lat'], selected_cafe['lng'])
            print(f"\n🔍 Searching for activities near {selected_cafe['name']}...")
        elif selected_restaurant:
            ref_coords = (selected_restaurant['lat'], selected_restaurant['lng'])
            print(f"\n🔍 Searching for activities near {selected_restaurant['name']}...")
            
        if ref_coords:
            activity_places = search_activity(
                request.location,
                theme_data.get("activity_category", "공원"),
                reference_coords=ref_coords,
                transport_mode=request.transportMode
            )
            selected_activity = activity_places[0] if activity_places else None

        # Build course from selected places
        steps = []
        step_id = 1
        
        # Add restaurant
        if selected_restaurant:
            place = selected_restaurant
            estimated_price = place.get("estimatedPrice")
            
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
            
            if selected_cafe:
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
        if selected_cafe:
            place = selected_cafe
            estimated_price = place.get("estimatedPrice")
            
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
            
            if selected_activity:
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
        if selected_activity:
            place = selected_activity
            
            # Get price for activity
            price_info = get_place_price_info(place["name"], request.location, place.get("category", ""), place_type="activity")
            estimated_price = None
            if price_info and price_info.get("price"):
                estimated_price = price_info["price"]
            elif place.get("estimatedPrice"):
                estimated_price = place["estimatedPrice"]
            
            # Check if this is a cultural activity
            cultural_activities = ["전시회", "콘서트", "공연", "뮤지컬", "연극", "미술관", "박물관"]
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
                            activity_step["name"] = event.get("place", place["name"])
                        if event.get("title"):
                            activity_step["description"] = event.get("title", "")
                        
                        print(f"🎭 Added cultural event: {event.get('title')}")
                        
                except Exception as e:
                    print(f"⚠️ Failed to fetch cultural event data: {e}")
            
            steps.append(activity_step)
        
        return {
            "title": theme_data.get("title", "데이트 코스"),
            "description": theme_data.get("description", ""),
            "totalTime": "약 3시간",
            "totalDistance": "1.5km",
            "cost": f"{request.restaurantBudget + request.cafeBudget}원",
            "steps": steps
        }
        
    except Exception as e:
        print(f"Error calling OpenAI: {e}")
        raise e
