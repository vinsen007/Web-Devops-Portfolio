#!/usr/bin/env python3
"""
twitter_post.py

Post a message (tweet) on Twitter (X) using the v2 API.
Requires a developer account and a Bearer Token (OAuth2.0).
"""

import os
import requests

def post_tweet(message: str):
    bearer_token = os.getenv("TWITTER_BEARER_TOKEN")
    if not bearer_token:
        raise SystemExit("Missing TWITTER_BEARER_TOKEN environment variable")

    url = "https://api.twitter.com/2/tweets"

    headers = {
        "Authorization": f"Bearer {bearer_token}",
        "Content-Type": "application/json"
    }

    payload = {
        "text": message
    }

    resp = requests.post(url, headers=headers, json=payload)

    if resp.status_code == 201:
        tweet = resp.json()
        print(f"✅ Tweet posted! ID={tweet['data']['id']} Text={tweet['data']['text']}")
    else:
        print(f"❌ Failed: {resp.status_code} {resp.text}")

if __name__ == "__main__":
    post_tweet("Hello Twitter (X)! 🚀 This is a test tweet made via Python.")
