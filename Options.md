# LLM Fallback Setup Guide for Resume Optimizer Application

This document outlines how to integrate and configure fallback LLM providers and models when OpenAI API limits are exceeded. It includes hosted APIs (Claude, Gemini, Cohere) and self-hosted open-source models (Mistral, LLaMA3) from HuggingFace.

---

## 🔹 1. OpenAI GPT (Primary)

* **Models**: gpt-3.5-turbo, gpt-4
* **API Key**: [https://platform.openai.com/account/api-keys](https://platform.openai.com/account/api-keys)

### Example (Python):

```python
import openai
openai.api_key = "your-openai-key"
response = openai.ChatCompletion.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Rewrite resume bullet..."}]
)
```

---

## 🔹 2. Anthropic Claude

* **Models**: Claude 3 Haiku (fastest), Sonnet, Opus
* **API Key**: [https://console.anthropic.com/](https://console.anthropic.com/)

### Install:

```bash
pip install anthropic
```

### Example:

```python
import anthropic
client = anthropic.Anthropic(api_key="your-anthropic-key")
response = client.messages.create(
    model="claude-3-haiku-20240307",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Rewrite resume bullet..."}]
)
```

---

## 🔹 3. Google Gemini (Pro)

* **Model**: Gemini 1.5 Pro
* **Access**: [https://ai.google.dev](https://ai.google.dev)

### Install:

```bash
pip install google-generativeai
```

### Example:

```python
import google.generativeai as genai

genai.configure(api_key="your-gemini-key")
model = genai.GenerativeModel("gemini-pro")
response = model.generate_content("Rewrite resume bullet...")
print(response.text)
```

---

## 🔹 4. Cohere Command R+

* **API Key**: [https://dashboard.cohere.com](https://dashboard.cohere.com)
* **Model**: `command-r-plus`

### Install:

```bash
pip install cohere
```

### Example:

```python
import cohere
co = cohere.Client("your-cohere-key")
response = co.generate(
    prompt="Rewrite resume bullet to include AWS, Docker...",
    model="command-r-plus",
    max_tokens=300
)
print(response.generations[0].text)
```

---

## 🔹 5. Together.ai (Unified Gateway for Open LLMs)

* **Access**: [https://together.ai](https://together.ai)
* **Supported Models**: mistral-7b-instruct, llama3-70b, mixtral, etc.

### Install:

```bash
pip install requests
```

### Example:

```python
import requests

def call_together(prompt):
    headers = {
        "Authorization": f"Bearer your-together-key",
        "Content-Type": "application/json"
    }
    json = {
        "model": "mistralai/Mistral-7B-Instruct-v0.1",
        "prompt": prompt,
        "max_tokens": 300
    }
    r = requests.post("https://api.together.xyz/v1/completions", headers=headers, json=json)
    return r.json()['choices'][0]['text']
```

---

## 🔹 6. HuggingFace Transformers (Local or Hosted)

* **Models**: `mistralai/Mistral-7B-Instruct`, `TheBloke/LLaMA-3-Instruct`, `OpenChat`
* **Access**: [https://huggingface.co/models](https://huggingface.co/models)

### Install:

```bash
pip install transformers accelerate torch
```

### Example:

```python
from transformers import pipeline

pipe = pipeline("text-generation", model="mistralai/Mistral-7B-Instruct-v0.1")
response = pipe("Rewrite this resume bullet to include AWS and Docker:", max_new_tokens=150)
print(response[0]['generated_text'])
```

---

## 🔹 7. Ollama (Local LLMs with One-Command Setup)

* **Install**: [https://ollama.com](https://ollama.com)
* **Models**: mistral, llama3, phi3, codellama

### Install:

```bash
brew install ollama
ollama run mistral
```

### Example:

```bash
curl http://localhost:11434/api/generate -d '{"model": "mistral", "prompt": "Rewrite resume bullet..."}'
```

---

## 🧠 Best Practice: Abstract Fallback Handler

```python
def rewrite_with_fallback(prompt):
    try:
        return call_openai(prompt)
    except RateLimitError:
        try:
            return call_claude(prompt)
        except:
            return call_local_model(prompt)
```

---

