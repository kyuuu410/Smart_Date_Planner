import requests
import json

url = "http://localhost:8000/api/courses/generate"

payload = {
    "location": "Gangnam",
    "vibe": "Romantic",
    "foodCategory": "Italian",
    "budget": "Expensive",
    "partner": "Girlfriend"
}

try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        print("Response JSON:")
        print(json.dumps(response.json(), indent=2))
    else:
        print("Error Response:")
        print(response.text)
except Exception as e:
    print(f"Request failed: {e}")
