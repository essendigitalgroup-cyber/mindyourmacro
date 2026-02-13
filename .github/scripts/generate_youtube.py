#!/usr/bin/env python3
"""
YouTube Generator for Mind Your Macro
"""

import json
from datetime import datetime
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv
import re

load_dotenv()
client = OpenAI()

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


def process_video(url, channel_name="YouTube"):
    print(f"\n📺 {url}")
    
    processed = load_processed()
    if url in processed:
        print(f"  ⏭️  Already processed")
        return []
    
    # Simulate video info (yt-dlp requires installation)
    video_info = {
        'title': 'Video at ' + url,
        'description': 'Video content',
        'url': url,
        'uploader': channel_name,
    }
    
    prompt = f"""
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

entities:
  - Entity (type)
"""
    agents = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    ).choices[0].message.content

    article_prompt = f"""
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
"""
    article = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": article_prompt}],
        temperature=0.7
    ).choices[0].message.content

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
    print("🎬 YouTube Generator")
    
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