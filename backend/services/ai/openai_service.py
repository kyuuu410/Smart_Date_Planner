"""
OpenAI GPT-4o-mini Service for Date Course Generation
"""
import os
import logging
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# Load .env from project root
env_path = Path(__file__).parent.parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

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

# Configure OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None


async def generate_course_openai(request):
    """Generate a date course using OpenAI GPT-4o-mini with real place search."""
    if not OPENAI_API_KEY or not client:
        raise Exception("OPENAI_API_KEY is not set in environment variables.")

    prompt = build_prompt(request)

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
        )
        
        # 2. Search & Select Cafe
        selected_cafe = None
        if selected_restaurant:
            ref_coords = (selected_restaurant['lat'], selected_restaurant['lng'])
            cafe_places = search_cafe(
                request.location,
                reference_coords=ref_coords,
                transport_mode=request.transportMode
            )
            selected_cafe = find_best_place_for_budget(
                cafe_places, request.cafeBudget, "cafe", request.location
            )
        else:
            cafe_places = search_cafe(request.location, transport_mode=request.transportMode)
            selected_cafe = find_best_place_for_budget(cafe_places, request.cafeBudget, "cafe", request.location)
            
        # 3. Search & Select Activity
        selected_activity = None
        ref_coords = None
        
        if selected_cafe:
            ref_coords = (selected_cafe['lat'], selected_cafe['lng'])
        elif selected_restaurant:
            ref_coords = (selected_restaurant['lat'], selected_restaurant['lng'])
            
        if ref_coords:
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
            steps.append(build_step(step_id, "restaurant", selected_restaurant, 
                                   theme_data.get("restaurant_category", "맛집")))
            step_id += 1
            
            if selected_cafe:
                steps.append(build_move_step(step_id, step_id - 1, step_id + 1))
                step_id += 1
        
        if selected_cafe:
            steps.append(build_step(step_id, "cafe", selected_cafe,
                                   theme_data.get("cafe_category", "카페"), "45분"))
            step_id += 1
            
            if selected_activity:
                steps.append(build_move_step(step_id, step_id - 1, step_id + 1))
                step_id += 1
        
        if selected_activity:
            # Get price for activity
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
        
        return build_course_response(
            theme_data.get("title", "데이트 코스"),
            theme_data.get("description", ""),
            steps,
            request
        )
        
    except Exception as e:
        logger.error(f"Error calling OpenAI: {e}")
        raise e
