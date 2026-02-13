#!/usr/bin/env python3
"""
YouTube Generator for Mind Your Macro
Uses OpenRouter API
"""

import json
from datetime import datetime
from pathlib import Path
import requests
import re

import os
from dotenv import load_dotenv
load_dotenv()

# OpenRouter Configuration
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

BASE_PATH = Path(__file__).parent.parent.parent
ARTICLES_PATH = BASE_PATH / "_posts"
AGENTS_PATH = BASE_PATH / "_agents"
DATA_PATH = BASE_PATH / "_data"
PROCESSED_FILE = DATA_PATH / ".processed_youtube.json"


def load_processed():
    if PROCESSED_FILE.exists():
        with open(PROCESSED_FILE) as f:
            return json.load(f)
    return []


def save_processed(processed):
    PROCESSED_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(PROCESSED_FILE, "w") as f:
        json.dump(processed, f)


def slugify(text):
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    text = re.sub(r"^-+|-+$", "", text)
    return text


def call_llm(prompt, model="openrouter/minimax/minimax-m2.1"):
    """Call OpenRouter API"""
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://mindyourmacro.com",
        "X-Title": "Mind Your Macro"
    }
    
    data = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3
    }
    
    response = requests.post(
        f"{OPENROUTER_BASE_URL}/chat/completions",
        headers=headers,
        json=data
    )
    
    return response.json()["choices"][0]["message"]["content"]


def process_video(url, channel_name="YouTube"):
    print(f"\n📺 {url}")
    
    processed = load_processed()
    if url in processed:
        print(f"  ⏭️  Already processed")
        return []
    
    video_info = {
        'title': 'Video at ' + url,
        'description': 'Video content',
        'url': url,
        'uploader': channel_name,
    }
    
    agents = call_llm(f"""
Create agents.yaml for YouTube video:

TITLE: {video_info['title']}
CHANNEL: {channel_name}
URL: {url}

Return YAML:
---
published: {datetime.now().strftime('%Y-%m-%d')}
source: YouTube - {channel_name}
original_url: {url}
duration: 10 min
views: 0

key_facts:
  - Fact 1
  - Fact 2

core_arguments:
  - Point 1

stance: Summary

topics:
  - youtube
  - macroeconomics
""")

    article = call_llm(f"""
Write 1000-1500 word article:

TITLE: {video_info['title']}
CHANNEL: {channel_name}

Format:
---
layout: post
title: \"[SEO TITLE]\"
date: {datetime.now().strftime('%Y-%m-%d')}
author: \"Mind Your Macro\"
video_url: {url}
---
[ARTICLE]
""")

    slug = slugify(video_info['title'])
    date_str = datetime.now().strftime('%Y-%m-%d')
    
    with open(AGENTS_PATH / f"{date_str}-{slug}.md", "w") as f:
        f.write(agents)
    with open(ARTICLES_PATH / f"{date_str}-{slug}.md", "w") as f:
        f.write(article)
    
    processed.append(url)
    save_processed(processed)
    return [f"{date_str}-{slug}.md"]


def main():
    print("🎬 YouTube Generator (OpenRouter)")
    
    import yaml
    channels_file = DATA_PATH / "youtube.yml"
    
    if not channels_file.exists():
        print("ℹ️  Create _data/youtube.yml with channels")
        return
    
    with open(channels_file) as f:
        config = yaml.safe_load(f)
    
    all_new = []
    for channel in config.get('channels', []):
        for video_url in channel.get('videos', []):
            new = process_video(video_url, channel['name'])
            all_new.extend(new)
    
    if all_new:
        print(f"\n✅ Generated: {len(all_new)} videos")
    else:
        print("\nℹ️  No new videos")


if __name__ == "__main__":
    main()