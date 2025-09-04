#!/usr/bin/env python3
"""
linkedin_post.py

Post a text update to your LinkedIn feed using the REST API.
"""

import os
import requests

def post_linkedin(message: str):
    access_token = os.getenv("LINKEDIN_ACCESS_TOKEN")
    author_urn = os.getenv("LINKEDIN_AUTHOR_URN")  # e.g. "urn:li:person:abc123"

    if not access_token or not author_urn:
        raise SystemExit("Missing LINKEDIN_ACCESS_TOKEN or LINKEDIN_AUTHOR_URN")

    url = "https://api.linkedin.com/v2/ugcPosts"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "X-Restli-Protocol-Version": "2.0.0",
        "Content-Type": "application/json"
    }

    payload = {
        "author": author_urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {
                    "text": message
                },
                "shareMediaCategory": "NONE"
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
        }
    }

    resp = requests.post(url, headers=headers, json=payload)

    if resp.status_code == 201:
        print("✅ Post successful!")
    else:
        print(f"❌ Failed: {resp.status_code} {resp.text}")

if __name__ == "__main__":
    post_linkedin("Hello LinkedIn! 🚀 This is a test post made via Python.")
