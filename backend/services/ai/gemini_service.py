"""
Gemini AI Service for Date Course Generation
"""
import os
import logging
import google.generativeai as genai

from .base_ai_service import (
    build_prompt,
    parse_ai_response,
    find_best_place_for_budget,
    build_step,
    build_move_step,
    add_cultural_event_info,
    build_course_response
)

logger = logging.getLogger(__name__)

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


async def generate_course_gemini(request):
    """Generate a date course using Gemini AI with real place search."""
    if not GEMINI_API_KEY:
        raise Exception("GEMINI_API_KEY is not set in environment variables.")

    model = genai.GenerativeModel('gemini-2.0-flash')
    prompt = build_prompt(request)

    try:
        response = model.generate_content(prompt)
        text = response.text
        theme_data = parse_ai_response(text)
        
        # Import search functions
        from services.maps.category_search import search_restaurant, search_cafe, search_activity
        from services.maps.blog_search import get_place_price_info
        
        # 1. Search & Select Restaurant
        logger.info(f"Searching for restaurants in {request.location}")
        restaurant_places = search_restaurant(
            request.location,
            theme_data.get("restaurant_category", "맛집"),
            transport_mode=request.transportMode
        )
        
        selected_restaurant = find_best_place_for_budget(
            restaurant_places, request.restaurantBudget, "restaurant", request.location
        ) if hasattr(request, 'restaurantBudget') else (restaurant_places[0] if restaurant_places else None)
        
        # 2. Search & Select Cafe
        selected_cafe = None
        ref_coords = None
        if selected_restaurant:
            ref_coords = (selected_restaurant['lat'], selected_restaurant['lng'])
            
        cafe_places = search_cafe(
            request.location,
            reference_coords=ref_coords,
            transport_mode=request.transportMode
        )
        
        if hasattr(request, 'cafeBudget'):
            selected_cafe = find_best_place_for_budget(
                cafe_places, request.cafeBudget, "cafe", request.location
            )
        else:
            selected_cafe = cafe_places[0] if cafe_places else None
            
        # 3. Search & Select Activity
        if selected_cafe:
            ref_coords = (selected_cafe['lat'], selected_cafe['lng'])
        elif selected_restaurant:
            ref_coords = (selected_restaurant['lat'], selected_restaurant['lng'])
            
        activity_places = search_activity(
            request.location,
            theme_data.get("activity_category", "공원"),
            reference_coords=ref_coords,
            transport_mode=request.transportMode
        )
        selected_activity = activity_places[0] if activity_places else None

        # Build course steps
        steps = []
        step_id = 1
        
        if selected_restaurant:
            # Get price info
            price_info = get_place_price_info(
                selected_restaurant["name"], request.location,
                selected_restaurant.get("category", "")
            )
            if price_info and price_info.get("price"):
                selected_restaurant["estimatedPrice"] = price_info["price"]
            
            steps.append(build_step(step_id, "restaurant", selected_restaurant,
                                   theme_data.get("restaurant_category", "맛집")))
            step_id += 1
            
            if selected_cafe:
                steps.append(build_move_step(step_id, step_id - 1, step_id + 1))
                step_id += 1
        
        if selected_cafe:
            # Get price info
            price_info = get_place_price_info(
                selected_cafe["name"], request.location,
                selected_cafe.get("category", "")
            )
            if price_info and price_info.get("price"):
                selected_cafe["estimatedPrice"] = price_info["price"]
            
            steps.append(build_step(step_id, "cafe", selected_cafe,
                                   theme_data.get("cafe_category", "카페"), "45분"))
            step_id += 1
            
            if selected_activity:
                steps.append(build_move_step(step_id, step_id - 1, step_id + 1))
                step_id += 1
        
        if selected_activity:
            # Get price info
            price_info = get_place_price_info(
                selected_activity["name"], request.location,
                selected_activity.get("category", ""), place_type="activity"
            )
            if price_info and price_info.get("price"):
                selected_activity["estimatedPrice"] = price_info["price"]
            
            activity_step = build_step(step_id, "activity", selected_activity,
                                       theme_data.get("activity_category", "활동"))
            activity_step = add_cultural_event_info(activity_step, request)
            steps.append(activity_step)
        
        # Build response based on request type
        if hasattr(request, 'restaurantBudget'):
            return build_course_response(
                theme_data.get("title", "데이트 코스"),
                theme_data.get("description", ""),
                steps,
                request
            )
        else:
            # Legacy response format
            return {
                "title": theme_data.get("title", "데이트 코스"),
                "description": theme_data.get("description", ""),
                "totalTime": "약 3시간",
                "totalDistance": "1.5km",
                "cost": getattr(request, 'budget', ''),
                "steps": steps
            }
        
    except Exception as e:
        logger.error(f"Error calling Gemini: {e}")
        raise e
