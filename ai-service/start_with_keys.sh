#!/bin/bash

# Set API keys for the LLM fallback system
# export ANTHROPIC_API_KEY="your-anthropic-api-key-here"

# Add your HuggingFace API key here (get it from https://huggingface.co/settings/tokens)
# export HUGGINGFACE_API_KEY="your-huggingface-api-key-here"

# Activate virtual environment and start the service
source venv/bin/activate
echo "🚀 Starting AI Service with LLM Fallback System..."
echo "📋 Available API Keys:"
echo "  - OpenAI: $(if [ -n "$OPENAI_API_KEY" ]; then echo "✅ Set"; else echo "❌ Not set"; fi)"
echo "  - Anthropic: $(if [ -n "$ANTHROPIC_API_KEY" ]; then echo "✅ Set"; else echo "❌ Not set"; fi)"
echo "  - Gemini: $(if [ -n "$GEMINI_API_KEY" ]; then echo "✅ Set"; else echo "❌ Not set"; fi)"
echo "  - HuggingFace: $(if [ -n "$HUGGINGFACE_API_KEY" ]; then echo "✅ Set"; else echo "❌ Not set"; fi)"
echo ""

# Start the service
uvicorn api:app --host 0.0.0.0 --port 8000 --reload 