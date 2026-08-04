from backend.services.naver_service import verify_place_with_naver
import os
from dotenv import load_dotenv

load_dotenv()

def test_verification():
    print("Testing Naver Place Verification...")
    
    # 1. Test with a known REAL place
    real_place = "성수 다로베"
    print(f"\n[Test 1] Verifying Real Place: {real_place}")
    result = verify_place_with_naver(real_place)
    if result:
        print(f"✅ Success: Found {result['name']}")
        print(f"   Address: {result['roadAddress']}")
    else:
        print("❌ Failed: Could not find real place.")

    # 2. Test with a likely FAKE/Hallucinated place
    fake_place = "성수동 구름 위를 걷는 파스타" # Made up name
    print(f"\n[Test 2] Verifying Fake Place: {fake_place}")
    result = verify_place_with_naver(fake_place)
    if result:
        print(f"⚠️ Warning: Found something for fake place: {result['name']}")
    else:
        print("✅ Success: Correctly identified as not found (or search returned nothing relevant).")

    # 3. Test with a Category Search (Strategy to fix hallucination)
    category_query = "성수동 파스타 맛집"
    print(f"\n[Test 3] Testing Category Search Strategy: {category_query}")
    result = verify_place_with_naver(category_query)
    if result:
        print(f"💡 Strategy: If AI hallucinates, we can search for '{category_query}' and get -> {result['name']}")
    else:
        print("❌ Failed to find anything for category search.")

if __name__ == "__main__":
    test_verification()
