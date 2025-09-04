import requests
import os

# Load environment variables
ACCESS_TOKEN = os.getenv("IG_ACCESS_TOKEN")
IG_USER_ID = os.getenv("IG_USER_ID")  # Instagram Business account ID

# Image URL and caption
image_url = "https://www.example.com/sample.jpg"
caption = "🚀 Automating Instagram posts with Python! #Python #Automation"

# Step 1: Create media object
create_url = f"https://graph.facebook.com/v18.0/{IG_USER_ID}/media"
payload = {
    "image_url": image_url,
    "caption": caption,
    "access_token": ACCESS_TOKEN
}
response = requests.post(create_url, data=payload)
result = response.json()
print("Media Object:", result)

# Step 2: Publish media object
if "id" in result:
    creation_id = result["id"]
    publish_url = f"https://graph.facebook.com/v18.0/{IG_USER_ID}/media_publish"
    publish_payload = {
        "creation_id": creation_id,
        "access_token": ACCESS_TOKEN
    }
    publish_response = requests.post(publish_url, data=publish_payload)
    print("Publish Response:", publish_response.json())
