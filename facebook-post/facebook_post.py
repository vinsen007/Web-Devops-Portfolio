import requests
import os

# Load environment variables
ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN")
PAGE_ID = os.getenv("FB_PAGE_ID")

# Message to post
message = "🚀 Automating Facebook posts with Python! #Python #Automation"

# Facebook Graph API endpoint
url = f"https://graph.facebook.com/{PAGE_ID}/feed"

# Payload
payload = {
    "message": message,
    "access_token": ACCESS_TOKEN
}

# Send POST request
response = requests.post(url, data=payload)

if response.status_code == 200:
    print("✅ Post successful:", response.json())
else:
    print("❌ Error:", response.json())
