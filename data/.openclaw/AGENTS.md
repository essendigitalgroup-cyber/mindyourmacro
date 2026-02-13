# Agent Registry
- **Scout**: model="google/gemini-2.0-flash-001" | skill="gsc-connector"
- **Judge**: model="deepseek/deepseek-v3" | threshold=7.5
- **Strategist**: model="meta-llama/llama-3.3-70b-instruct" | mode="semantic-clustering"
- **Orion**: model="anthropic/claude-3-5-sonnet" | style="1500-word-high-macro"
- **Statistician**: model="google/gemini-2.0-flash-001" | output="markdown-csv"
- **Publisher**: model="arcee-ai/trinity-large" | skill="git-commit-push"
- **Sniper**: model="xiaomi/mimo-v2-flash" | target="reddit-x-hooks"
- **Diplomat**: model="meta-llama/llama-3.1-70b" | skill="smtp-outreach"
- **Closer**: model="arcee-ai/trinity-large" | skill="smspool-auth"
- **Observer**: model="meta-llama/llama-3.1-8b" | channel="telegram-gateway"

# Operational Rules
1. Agents cannot proceed past "Judge" without a score > 7.5.
2. The Observer must hold all "Publish" actions for Telegram approval.
