#!/usr/bin/env python3
"""
RSS Article Generator for Mind Your Macro
Uses OpenRouter API (works with MiniMax and other models)
"""

import feedparser
import yaml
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
PROCESSED_FILE = DATA_PATH / ".processed_rss.json"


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


def generate_agents_md(entry, summary, source_info):
    prompt = f"""
Create agents.yaml summary:

SOURCE: {source_info['name']}
TITLE: {entry.get('title', 'No title')}
URL: {entry.get('link', 'No URL')}
SUMMARY: {summary[:500]}

Return valid YAML:
---
published: {datetime.now().strftime('%Y-%m-%d')}
source: {source_info['name']}
original_url: {entry.get('link', '')}
reading_time: 5 min

key_facts:
  - Fact 1
  - Fact 2
  - Fact 3

core_arguments:
  - Point 1
  - Point 2

stance: Summary conclusion

topics:
  - tag1
  - tag2

entities:
  - Entity (type)
"""
    return call_llm(prompt)


def generate_article(entry, agents_content, source_info):
    prompt = f"""
Write 1000-1500 word SEO article for Mind Your Macro (macroeconomics for normal people).

SOURCE: {source_info['name']}
TITLE: {entry.get('title', 'No title')}
SUMMARY: {entry.get('summary', '')[:500]}

AGENTS YAML:
{agents_content}

Format:
---
layout: post
title: \"[SEO TITLE]\"
date: {datetime.now().strftime('%Y-%m-%d')}
author: \"Mind Your Macro\"
excerpt: \"[150 chars]\"
tags: [tag1, tag2]
categories: [macroeconomics, investing]
---

[ARTICLE - simple terms, actionable insights, headings]
"""
    return call_llm(prompt)


def process_feed(feed_url, source_info):
    print(f"\n📡 Processing: {source_info['name']}")
    feed = feedparser.parse(feed_url)
    if feed.bozo:
        print(f"  ⚠️  Feed error")
        return []
    
    processed = load_processed()
    new_articles = []
    
    for entry in feed.entries[:3]:
        url = entry.get('link', '')
        if url in processed:
            continue
        
        print(f"  ✨ {entry.get('title', 'No title')[:50]}...")
        
        summary = entry.get('summary', '')
        agents = generate_agents_md(entry, summary, source_info)
        article = generate_article(entry, agents, source_info)
        
        slug = slugify(entry.get('title', 'article'))
        date_str = datetime.now().strftime('%Y-%m-%d')
        
        with open(AGENTS_PATH / f"{date_str}-{slug}.md", "w") as f:
            f.write(agents)
        with open(ARTICLES_PATH / f"{date_str}-{slug}.md", "w") as f:
            f.write(article)
        
        processed.append(url)
        new_articles.append(f"{date_str}-{slug}.md")
    
    save_processed(processed)
    return new_articles


def main():
    print("🤖 Mind Your Macro - RSS Generator (OpenRouter)")
    
    with open(DATA_PATH / "feeds.yml") as f:
        config = yaml.safe_load(f)
    
    all_new = []
    for feed_config in config.get('feeds', []):
        new = process_feed(feed_config['url'], feed_config)
        all_new.extend(new)
    
    if all_new:
        print(f"\n✅ Generated: {len(all_new)} articles")
    else:
        print("\nℹ️  No new articles")


if __name__ == "__main__":
    main()