# LLM Fallback System Setup Guide

This guide explains how to set up API keys for the LLM fallback system in the Resume Optimizer application.

## 🔑 Required API Keys

The system automatically falls back between providers in this priority order:
1. **OpenAI** (Primary)
2. **Google Gemini Pro** (Secondary)
3. **Anthropic Claude** (Tertiary)
4. **Cohere** (Quaternary)
5. **Together.ai** (Quinary)
6. **HuggingFace** (Senary - Free tier available!)
7. **Ollama** (Local - if available)

## 📝 Setting Up API Keys

### 1. OpenAI (Required - Primary)
```bash
export OPENAI_API_KEY="your-openai-api-key"
```

Get your key from: https://platform.openai.com/account/api-keys

### 2. Google Gemini Pro (Recommended - Secondary)
```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

Get your key from: https://ai.google.dev/

### 3. Anthropic Claude (Recommended - Tertiary)
```bash
export ANTHROPIC_API_KEY="your-anthropic-api-key"
```

Get your key from: https://console.anthropic.com/

### 4. Cohere (Optional)
```bash
export COHERE_API_KEY="your-cohere-api-key"
```

Get your key from: https://dashboard.cohere.com/

### 5. Together.ai (Optional)
```bash
export TOGETHER_API_KEY="your-together-api-key"
```

Get your key from: https://together.ai/

### 6. HuggingFace (Optional)
```bash
export HUGGINGFACE_API_KEY="your-huggingface-api-key"
```

Get your key from: https://huggingface.co/settings/tokens

**Note**: HuggingFace offers free inference API calls for many models, making it a great cost-effective option!

## 🚀 Quick Setup

### Option 1: Environment Variables (Recommended)
Add to your `~/.zshrc` or `~/.bashrc`:
```bash
# LLM API Keys
export OPENAI_API_KEY="your-openai-key"
export GEMINI_API_KEY="your-gemini-key"
export ANTHROPIC_API_KEY="your-anthropic-key"
```

Then reload:
```bash
source ~/.zshrc
```

### Option 2: .env File
Create a `.env` file in the `ai-service` directory:
```bash
OPENAI_API_KEY=your-openai-key
GEMINI_API_KEY=your-gemini-key
ANTHROPIC_API_KEY=your-anthropic-key
COHERE_API_KEY=your-cohere-key
TOGETHER_API_KEY=your-together-key
HUGGINGFACE_API_KEY=your-huggingface-key
```

## 🧪 Testing the Setup

### 1. Test Provider Configuration
```bash
cd ai-service
python test_fallback.py
```

### 2. Test via API
```bash
# Start the AI service
uvicorn api:app --host 0.0.0.0 --port 8000

# Check LLM status
curl http://localhost:8000/llm-status

# Test LLM with fallback
curl -X POST "http://localhost:8000/test-llm" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, this is a test of the LLM fallback system."}'
```

## 🔧 Local Setup (Ollama)

For local LLM support, install Ollama:

### macOS
```bash
brew install ollama
ollama run mistral
```

### Linux
```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama run mistral
```

## 📊 Monitoring Fallback Usage

The system automatically logs fallback attempts. You can monitor them via:

```bash
# Check current provider
curl http://localhost:8000/llm-status

# View fallback history in the response
```

## 💡 Best Practices

1. **Start with OpenAI**: It's the most reliable and cost-effective for most use cases
2. **Add Gemini as backup**: Google's Gemini Pro is fast and reliable
3. **Use Claude for complex tasks**: Anthropic's Claude is excellent for nuanced writing
4. **Monitor usage**: Check the fallback history to understand which providers are being used
5. **Set up local Ollama**: For development and testing without API costs

## 🚨 Troubleshooting

### Common Issues

1. **"No LLM providers are available"**
   - Check that at least one API key is set
   - Verify the API key is valid and has credits

2. **"OpenAI quota exceeded"**
   - The system will automatically fall back to the next available provider
   - Check your OpenAI usage at https://platform.openai.com/usage

3. **"Gemini error"**
   - Verify your Gemini API key is correct
   - Check Gemini usage limits

4. **"Anthropic error"**
   - Verify your Anthropic API key is correct
   - Check Claude usage limits

### Debug Mode

Enable debug logging by setting the environment variable:
```bash
export LOG_LEVEL=DEBUG
```

## 📈 Cost Optimization

- **OpenAI**: Most cost-effective for general use
- **Gemini**: Good balance of cost and performance
- **Claude**: Best for complex writing tasks
- **Local Ollama**: Free but requires local resources

## 🔄 Automatic Fallback Behavior

The system automatically:
1. Tries OpenAI first
2. Falls back to Gemini if OpenAI fails
3. Falls back to Claude if Gemini fails
4. Continues through the priority list
5. Logs all attempts for monitoring
6. Returns to OpenAI when quota resets (manual reset required)

## 📞 Support

If you encounter issues:
1. Check the API key setup
2. Verify provider availability
3. Check the fallback history
4. Test with the provided test script 