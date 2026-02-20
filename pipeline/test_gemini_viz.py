import os
import sys
import logging

# Add pipeline root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from swarm.visuals.director import VisualsDirectorAgent

logging.basicConfig(level=logging.INFO)

def test():
    director = VisualsDirectorAgent()
    sample_md = """---
title: The Future of Gold Security in 2026
---
## Introduction
Gold has always been a safe haven, but in 2026, the digital-physical interface is changing how we store value.

## Biometric Vaults
Modern vaulting now requires advanced biometrics.

## Conclusion
Stay safe and secure.
"""
    print("🎬 Starting Visual Enhancement Test...")
    enhanced = director.enhance_content(sample_md, "test-gemini-article")
    if enhanced == sample_md:
        print("⚠️  Content was NOT enhanced (returned original).")
    else:
        print("✅ SUCCESS: Content enhanced!")
    print("\n--- ENHANCED CONTENT ---")
    print(enhanced[:500] + "...")
    print("------------------------")

if __name__ == "__main__":
    test()
