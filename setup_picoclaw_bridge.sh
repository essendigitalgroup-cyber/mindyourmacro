#!/bin/bash
set -e

# Configuration
INSTALL_DIR="$HOME/picoclaw"
BIN_URL="https://github.com/sipeed/picoclaw/releases/download/v0.1.1/picoclaw-darwin-arm64"
BINARY_NAME="picoclaw"
PIPELINE_DIR="/Users/suwaid/.gemini/antigravity/scratch/mindyourmacro"

echo "🦐 Installing PicoClaw Bridge..."

# 1. Create Directories
mkdir -p "$INSTALL_DIR/bin"
mkdir -p "$HOME/.picoclaw/workspace/skills/antigravity"
mkdir -p "$HOME/.picoclaw/config"

# 2. Download Binary
echo "⬇️ Downloading PicoClaw (v0.1.1)..."
curl -L -o "$INSTALL_DIR/bin/$BINARY_NAME" "$BIN_URL"
chmod +x "$INSTALL_DIR/bin/$BINARY_NAME"

# 3. Create Config (with Discord Placeholder)
echo "⚙️ Configuring ~/.picoclaw/config.json..."
cat > "$HOME/.picoclaw/config.json" <<EOF
{
  "agents": {
    "defaults": {
      "model": "google/gemini-2.0-flash-001",
      "restrict_to_workspace": false
    }
  },
  "providers": {
    "openrouter": {
      "api_key": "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"
    }
  },
  "channels": {
    "discord": {
      "enabled": true,
      "token": "MTQ3MjY4NjM5MjUzMzQ1NDg1OA.GnO4Dy.n8YZ_TeQW_db5FU9EY2vp5MWOxiNCTVZ8tTD5M",
      "allow_from": [] 
    }
  }
}
EOF

# 4. Install Antigravity Skill
echo "🧠 Installing Antigravity Skill..."
cat > "$HOME/.picoclaw/workspace/skills/antigravity/SKILL.md" <<EOF
---
name: antigravity
description: Control the MindYourMacro content pipeline.
---

# Antigravity Control

You can control the content pipeline using the following command.

## Run Production Cycle

To generate a new article based on approved topics:

\`\`\`bash
cd $PIPELINE_DIR
python3 pipeline/runners/production_run.py
\`\`\`

## Run Newsroom (Daily Sync)

To fetch news and balance the editorial calendar:

\`\`\`bash
cd $PIPELINE_DIR
python3 pipeline/runners/newsroom_runner.py
\`\`\`

## Check Status

To check the latest drafts:

\`\`\`bash
ls -lt $PIPELINE_DIR/site/_posts | head -n 5
\`\`\`
EOF

# 5. Instructions
echo ""
echo "✅ Installation Complete!"
echo ""
echo "👉 NEXT STEPS:"
echo "1. Edit Config:  vim ~/.picoclaw/config.json"
echo "   - Add your 'discord.token'"
echo "   - Add your 'providers.openrouter.api_key' (or other provider)"
echo ""
echo "2. Add to PATH:  export PATH=\$PATH:$INSTALL_DIR/bin"
echo ""
echo "3. Run Gateway:  picoclaw gateway"
echo ""
echo "4. In Discord:   Talk to your bot!"
echo "   - 'Run the production pipeline'"
echo "   - 'Check the newsroom'"
