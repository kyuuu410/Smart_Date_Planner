import os
import requests
import re
from dotenv import load_dotenv

load_dotenv()

SEARCH_CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
SEARCH_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")

def search_blog_for_price(place_name: str, location: str = ""):
    """
    Search Naver Blog API for price information about a place.
    Returns extracted price or None.
    """
    if not SEARCH_CLIENT_ID or not SEARCH_CLIENT_SECRET:
        print("⚠️ Naver Search API keys missing")
        return None
    
    # Try multiple search queries for better results
    queries = [
        f"{place_name} 가격",
        f"{place_name} 메뉴 가격",
        f"{place_name} 후기",
        f"{location} {place_name}" if location else place_name
    ]
    
    all_prices = []
    
    for query in queries:
        url = "https://openapi.naver.com/v1/search/blog.json"
        headers = {
            "X-Naver-Client-Id": SEARCH_CLIENT_ID,
            "X-Naver-Client-Secret": SEARCH_CLIENT_SECRET
        }
        params = {
            "query": query,
            "display": 10,  # Get top 10 blog posts
            "sort": "sim"  # Sort by similarity
        }
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                
                # Collect all descriptions
                for item in data.get("items", []):
                    title = item.get("title", "").replace("<b>", "").replace("</b>", "")
                    description = item.get("description", "").replace("<b>", "").replace("</b>", "")
                    combined_text = title + " " + description
                    
                    # Extract prices from text
                    prices = extract_all_prices_from_text(combined_text)
                    all_prices.extend(prices)
                    
            else:
                print(f"⚠️ Naver Blog API error: {response.status_code}")
        except Exception as e:
            print(f"❌ Error searching blogs with query '{query}': {e}")
    
    if all_prices:
        # Remove outliers and get median
        all_prices.sort()
        # Remove top and bottom 20% to eliminate outliers
        if len(all_prices) >= 5:
            trim_count = len(all_prices) // 5
            all_prices = all_prices[trim_count:-trim_count] if trim_count > 0 else all_prices
        
        median_price = all_prices[len(all_prices) // 2]
        print(f"💰 Found price from blog: {place_name} = {median_price:,}원 (from {len(all_prices)} mentions)")
        return median_price
    else:
        print(f"📝 No price found in blogs for: {place_name}")
        
    return None

def extract_all_prices_from_text(text):
    """
    Extract all price mentions from text and return as list.
    """
    if not text:
        return []
    
    prices = []
    
    # Pattern 1: "만원" format with optional 천원 (e.g., "2만원", "3만5천원", "3만 5천원")
    man_pattern = r'(\d+)\s*만\s*(\d+)?\s*천?\s*원'
    matches = re.finditer(man_pattern, text)
    for match in matches:
        man = int(match.group(1)) * 10000
        chun = int(match.group(2)) * 1000 if match.group(2) else 0
        price = man + chun
        if 1000 <= price <= 500000:  # Reasonable range
            prices.append(price)
    
    # Pattern 2: "천원" format (e.g., "8천원", "15천원")
    chun_pattern = r'(\d+)\s*천\s*원'
    matches = re.finditer(chun_pattern, text)
    for match in matches:
        price = int(match.group(1)) * 1000
        if 1000 <= price <= 500000:
            prices.append(price)
    
    # Pattern 3: Direct number with "원" (e.g., "15000원", "20,000원")
    won_pattern = r'(\d{1,3}(?:,\d{3})*|\d{4,6})\s*원'
    matches = re.finditer(won_pattern, text)
    for match in matches:
        price_str = match.group(1).replace(',', '')
        price = int(price_str)
        if 1000 <= price <= 500000:
            prices.append(price)
    
    # Pattern 4: "만" without "원" (e.g., "2만", "3만5")
    simple_man_pattern = r'(\d+)\s*만\s*(\d+)?(?!\s*원)'
    matches = re.finditer(simple_man_pattern, text)
    for match in matches:
        man = int(match.group(1)) * 10000
        chun = int(match.group(2)) * 1000 if match.group(2) else 0
        price = man + chun
        if 1000 <= price <= 500000:
            prices.append(price)
    
    # Pattern 5: Price with "~" range (e.g., "1만~2만", "15000~20000")
    range_pattern = r'(\d+(?:,\d{3})*)\s*~\s*(\d+(?:,\d{3})*)\s*원'
    matches = re.finditer(range_pattern, text)
    for match in matches:
        low = int(match.group(1).replace(',', ''))
        high = int(match.group(2).replace(',', ''))
        avg_price = (low + high) // 2
        if 1000 <= avg_price <= 500000:
            prices.append(avg_price)
    
    return prices

def get_place_price_info(place_name: str, location: str = "", category: str = "", place_type: str = ""):
    """
    Get comprehensive price information for a place.
    Returns 2-person price for date planning (couples).
    
    Args:
        place_type: "restaurant", "cafe", "activity" - used to determine multiplier
    """
    # Check if it's a free venue first
    if is_free_venue(place_name, category):
        print(f"🆓 Free venue detected: {place_name}")
        return {
            "price": 0,
            "source": "free",
            "confidence": "high",
            "per_person": 0,
            "note": "무료"
        }
    
    # Try blog search
    blog_price = search_blog_for_price(place_name, location)
    
    if blog_price:
        # Validate price against category limits
        validated_price = validate_price_by_category(blog_price, category, place_name)
        
        if validated_price != blog_price:
            print(f"⚠️ Price adjusted from {blog_price:,}원 to {validated_price:,}원 for {place_name}")
        
        # Calculate 2-person price based on place type
        per_person_price = validated_price
        two_person_price = calculate_couple_price(validated_price, category, place_type, place_name)
        
        print(f"💑 2인 기준 가격: {place_name} = {two_person_price:,}원 (1인 {per_person_price:,}원)")
        
        return {
            "price": two_person_price,
            "source": "blog",
            "confidence": "high",
            "per_person": per_person_price,
            "note": "2인 기준"
        }
    
    # Fallback: return None to use category-based estimation
    return None


def calculate_couple_price(per_person_price: int, category: str = "", place_type: str = "", place_name: str = "") -> int:
    """
    Calculate price for 2 people (couple/date).
    
    Logic:
    - Restaurant/Cafe: 1인 메뉴 가격 × 2
    - Movie theater: 2인 티켓 가격 (이미 1인 가격이면 ×2)
    - Museum/Exhibition: 2인 입장료 (×2)
    - Park/Free venues: 무료
    - Activities: 대부분 ×2 (방탈출, 보드게임 등)
    """
    
    # Categories that are typically already total price (not per person)
    total_price_keywords = [
        "뷔페", "코스요리", "세트", "2인", "커플"
    ]
    
    # Check if price is already for 2 people
    for keyword in total_price_keywords:
        if keyword in place_name.lower() or (category and keyword in category.lower()):
            print(f"  → 이미 세트/2인 가격으로 추정: {per_person_price:,}원")
            return per_person_price
    
    # Categories that need ×2 multiplier
    if place_type in ["restaurant", "cafe"]:
        # 레스토랑/카페: 1인 대표메뉴 가격 × 2
        return per_person_price * 2
    
    elif place_type == "activity":
        # 활동 유형별 처리
        if any(k in category.lower() for k in ["영화", "영화관"]):
            # 영화: 1인 티켓 × 2
            return per_person_price * 2
        elif any(k in category.lower() for k in ["전시", "미술관", "박물관"]):
            # 전시/박물관: 1인 입장료 × 2
            return per_person_price * 2
        elif any(k in category.lower() for k in ["방탈출", "보드게임"]):
            # 방탈출/보드게임: 보통 인당 요금 × 2
            return per_person_price * 2
        elif any(k in category.lower() for k in ["놀이공원", "테마파크"]):
            # 놀이공원: 1인 자유이용권 × 2
            return per_person_price * 2
        else:
            # 기타 활동: 기본 ×2
            return per_person_price * 2
    
    # Default: assume per-person price, multiply by 2
    return per_person_price * 2

def is_free_venue(place_name: str, category: str = ""):
    """
    Check if a venue is typically free (parks, public spaces, etc.)
    """
    free_keywords = [
        "공원", "산책로", "호수", "강변", "광장", "전망대",
        "야외", "해변", "바닷가", "둘레길", "숲길"
    ]
    
    # Check place name
    for keyword in free_keywords:
        if keyword in place_name:
            return True
    
    # Check category
    if category:
        for keyword in free_keywords:
            if keyword in category:
                return True
    
    return False

def validate_price_by_category(price: int, category: str = "", place_name: str = "") -> int:
    """
    Validate and cap prices based on category to filter out unrealistic values.
    """
    # Category-based price limits (max reasonable price)
    CATEGORY_LIMITS = {
        # Restaurants
        "한식": 100000,
        "양식": 150000,
        "일식": 150000,
        "중식": 80000,
        "이탈리안": 150000,
        "프렌치": 200000,
        "스테이크": 150000,
        "파스타": 80000,
        "피자": 60000,
        "브런치": 50000,
        "뷔페": 100000,
        
        # Cafes
        "카페": 30000,
        "디저트": 30000,
        "베이커리": 25000,
        "커피": 20000,
        
        # Activities
        "영화관": 20000,
        "박물관": 30000,
        "미술관": 30000,
        "전시": 40000,
        "공원": 20000,
        "놀이공원": 70000,
    }
    
    # Minimum reasonable prices
    MIN_PRICE = 3000  # Minimum 3,000원
    
    # Check if price is too low
    if price < MIN_PRICE:
        print(f"⚠️ Price too low ({price:,}원), setting to minimum {MIN_PRICE:,}원")
        return MIN_PRICE
    
    # Find matching category limit
    max_limit = 200000  # Default max
    
    for cat_keyword, limit in CATEGORY_LIMITS.items():
        if category and cat_keyword in category:
            max_limit = limit
            break
        if place_name and cat_keyword in place_name:
            max_limit = limit
            break
    
    # Cap price if it exceeds category limit
    if price > max_limit:
        print(f"⚠️ Price {price:,}원 exceeds {category} limit of {max_limit:,}원")
        return max_limit
    
    return price
