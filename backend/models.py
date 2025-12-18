from pydantic import BaseModel
from typing import List, Optional

class CourseRequest(BaseModel):
    location: str
    vibe: str
    foodCategory: str
    activity: Optional[str] = "영화"  # 영화, 전시회, 공원산책, 쇼핑, 노래방, 방탈출, 보드게임, 놀이공원
    dislikedFood: Optional[str] = None
    restaurantBudget: int = 50000  # 2인 식사 예산 (원)
    cafeBudget: int = 20000        # 2인 카페 예산 (원)
    partner: str
    transportMode: Optional[str] = "도보"  # 도보, 차량, 대중교통
    date: Optional[str] = None  # Date in YYYY-MM-DD format for culture events

class Step(BaseModel):
    id: int
    type: str  # restaurant, cafe, activity, move
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    location: Optional[str] = None
    time: Optional[str] = None
    rating: Optional[float] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    estimatedPrice: Optional[int] = None  # Price in KRW
    # Cultural event fields
    event_title: Optional[str] = None
    event_dates: Optional[str] = None
    is_cultural_event: Optional[bool] = False
    # For move steps
    mode: Optional[str] = None
    duration: Optional[str] = None
    distance: Optional[str] = None
    startId: Optional[int] = None
    endId: Optional[int] = None

class RouteSegment(BaseModel):
    path: List[List[float]]
    distance: int
    duration: int
    from_place: str = None  # 'from' is a reserved keyword in Python
    to_place: str = None    # 'to' is fine but let's be consistent or map it
    segmentIndex: int

    class Config:
        fields = {
            'from_place': 'from',
            'to_place': 'to'
        }

class CourseResponse(BaseModel):
    title: str
    description: str
    totalTime: str
    totalDistance: str
    cost: str
    steps: List[Step]
    path: Optional[List[List[float]]] = None
    routeSegments: Optional[List[dict]] = None # Using dict for flexibility or RouteSegment if strict
