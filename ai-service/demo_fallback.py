#!/usr/bin/env python3
"""
LLM Fallback System Demonstration

This script demonstrates the automatic fallback between different LLM providers
when API limits are exceeded.
"""

import os
import time
import requests
from llm_fallback import llm_handler, rewrite_with_fallback

def demo_fallback_system():
    """Demonstrate the LLM fallback system"""
    print("🎭 LLM Fallback System Demonstration")
    print("=" * 60)
    
    # Set up API keys
    # os.environ['ANTHROPIC_API_KEY'] = "your-anthropic-api-key-here"
    
    # Add your HuggingFace API key here (get it from https://huggingface.co/settings/tokens)
    # os.environ['HUGGINGFACE_API_KEY'] = "your-huggingface-api-key-here"
    
    # Check available providers
    available_providers = llm_handler.get_available_providers()
    print(f"🔧 Available providers: {[p.value for p in available_providers]}")
    print()
    
    # Test prompts
    test_prompts = [
        "Rewrite this resume bullet to include AWS and Docker: 'Developed a web application using Python and React.'",
        "Improve this job description: 'Looking for a software engineer with Python experience.'",
        "Generate a professional summary for a data scientist with 3 years experience."
    ]
    
    for i, prompt in enumerate(test_prompts, 1):
        print(f"📝 Test {i}: {prompt}")
        print("-" * 50)
        
        try:
            start_time = time.time()
            response = rewrite_with_fallback(prompt, max_tokens=200, temperature=0.7)
            end_time = time.time()
            
            current_provider = llm_handler.get_current_provider()
            print(f"✅ Success! Used provider: {current_provider}")
            print(f"⏱️  Response time: {end_time - start_time:.2f} seconds")
            print(f"📄 Response: {response[:100]}...")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print()
        time.sleep(1)  # Brief pause between tests
    
    # Show fallback history
    history = llm_handler.get_fallback_history()
    if history:
        print("📊 Fallback History:")
        print("-" * 30)
        for attempt in history:
            timestamp = time.strftime('%H:%M:%S', time.localtime(attempt['timestamp']))
            status = "✅" if attempt['success'] else "❌"
            print(f"{timestamp} {status} {attempt['from_provider']} → {attempt['to_provider']}")
            if not attempt['success'] and 'error' in attempt:
                print(f"    Error: {attempt['error'][:50]}...")
    
    print("\n🎉 Demonstration complete!")

def test_api_endpoints():
    """Test the API endpoints"""
    print("\n🌐 Testing API Endpoints")
    print("=" * 40)
    
    base_url = "http://localhost:8000"
    
    # Test LLM status
    try:
        response = requests.get(f"{base_url}/llm-status")
        if response.status_code == 200:
            data = response.json()
            print("✅ LLM Status endpoint working")
            print(f"   Current provider: {data['data']['current_provider']}")
            print(f"   Available providers: {data['data']['available_providers']}")
        else:
            print(f"❌ LLM Status failed: {response.status_code}")
    except Exception as e:
        print(f"❌ LLM Status error: {str(e)}")
    
    # Test LLM with fallback
    try:
        response = requests.post(
            f"{base_url}/test-llm",
            json={"text": "Test the fallback system"},
            timeout=30
        )
        if response.status_code == 200:
            data = response.json()
            print("✅ Test LLM endpoint working")
            print(f"   Response: {data['data']['response'][:50]}...")
        else:
            print(f"❌ Test LLM failed: {response.status_code}")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Test LLM error: {str(e)}")

if __name__ == "__main__":
    print("🚀 Starting LLM Fallback System Demo")
    print("Make sure the AI service is running on http://localhost:8000")
    print()
    
    # Demo the fallback system
    demo_fallback_system()
    
    # Test API endpoints
    test_api_endpoints() 