import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000/api"
EMAIL = f"test_user_{int(time.time())}@example.com"
PASSWORD = "password123"

def print_step(step):
    print(f"\n=== {step} ===")

def run_tests():
    session = requests.Session()
    
    # 1. Register
    print_step("1. Registering User")
    res = session.post(f"{BASE_URL}/auth/signup", json={
        "email": EMAIL,
        "password": PASSWORD
    })
    print(f"Status: {res.status_code}, Response: {res.text}")
    if res.status_code != 201:
        print("Registration failed (might already exist)")
        
    # 2. Login
    print_step("2. Logging In")
    res = session.post(f"{BASE_URL}/auth/login", json={
        "email": EMAIL,
        "password": PASSWORD
    })
    print(f"Status: {res.status_code}")
    if res.status_code != 200:
        print("Login failed")
        return
    
    token = res.json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # 3. Create Company (if needed)
    print_step("3. Creating/Checking Company")
    # Check if company exists
    res = session.get(f"{BASE_URL}/company/", headers=headers)
    if res.status_code == 404 or res.json() is None:
        print("Creating new company...")
        res = session.post(f"{BASE_URL}/company/", headers=headers, json={
            "name": "Test Company",
            "type": "Tech",
            "industry": "Software",
            "address": "123 Test St",
            "website": "https://test.com"
        })
        print(f"Create Company Status: {res.status_code}")
    else:
        print("Company already exists")

    # 4. Create Content
    print_step("4. Creating Content")
    res = session.post(f"{BASE_URL}/content/", headers=headers, json={
        "title": "Test Content 1",
        "body": "This is a test content body.",
        "status": "draft"
    })
    print(f"Status: {res.status_code}, Response: {res.text}")
    if res.status_code != 201:
        return
    content_id = res.json()['id']
    
    # 5. List Content
    print_step("5. Listing Content")
    res = session.get(f"{BASE_URL}/content/", headers=headers)
    print(f"Status: {res.status_code}")
    contents = res.json()
    print(f"Found {len(contents)} contents")
    found = any(c['id'] == content_id for c in contents)
    print(f"Newly created content found: {found}")
    
    # 6. Get Content Details
    print_step("6. Get Content Details")
    res = session.get(f"{BASE_URL}/content/{content_id}", headers=headers)
    print(f"Status: {res.status_code}")
    print(f"Title: {res.json()['title']}")
    
    # 7. Update Content
    print_step("7. Update Content")
    res = session.put(f"{BASE_URL}/content/{content_id}", headers=headers, json={
        "title": "Updated Test Content",
        "status": "scheduled",
        "scheduled_at": "2025-01-01T12:00:00Z"
    })
    print(f"Status: {res.status_code}, Response: {res.text}")
    
    # Verify Update
    res = session.get(f"{BASE_URL}/content/{content_id}", headers=headers)
    print(f"Updated Title: {res.json()['title']}")
    print(f"Updated Status: {res.json()['status']}")
    
    # 8. Delete Content
    print_step("8. Delete Content")
    res = session.delete(f"{BASE_URL}/content/{content_id}", headers=headers)
    print(f"Status: {res.status_code}")
    
    # Verify Delete
    res = session.get(f"{BASE_URL}/content/{content_id}", headers=headers)
    print(f"Get after delete status: {res.status_code} (Expected 404)")

    # Example API flow for end-to-end content creation

    """
    1. User starts content creation (POST /api/content/create_flow)
    2. Agent returns questions, user answers (POST /api/content/agent_session/{id}/answers)
    3. Agent generates script, backend creates ContentVersion
    4. Optionally, backend triggers audio_worker for ElevenLabs audio
    5. User can schedule content (POST /api/content/schedules)
    6. Content appears in calendar (GET /api/content/schedules/{company_id})
    """

    # 1. Start content creation
    resp = requests.post("http://localhost:5000/api/content/create_flow", json={
        "title": "AI Product Launch",
        "start_prompt": "We are launching a new AI product. Help us create a campaign script."
    })
    print(resp.json())

    # 2. Submit answers (simulate)
    agent_session_id = resp.json()["agent_session_id"]
    answers = {"goal": "Announce new product", "audience": "Tech leaders"}
    resp2 = requests.post(f"http://localhost:5000/api/content/agent_session/{agent_session_id}/answers", json={"answers": answers})
    print(resp2.json())

    # 3. Schedule content
    resp3 = requests.post("http://localhost:5000/api/content/schedules", json={
        "content_id": resp.json()["content_id"],
        "publish_at": "2026-01-10T10:00:00Z",
        "channels": {"linkedin": True, "twitter": True}
    })
    print(resp3.json())

    # 4. Get calendar
    resp4 = requests.get("http://localhost:5000/api/content/schedules/1")
    print(resp4.json())

if __name__ == "__main__":
    try:
        run_tests()
    except Exception as e:
        print(f"Error: {e}")
