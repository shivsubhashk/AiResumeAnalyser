#!/usr/bin/env python3
"""
Test script for LLM Fallback System
"""

import os
import sys
from llm_fallback import llm_handler, rewrite_with_fallback

def test_fallback_system():
    """Test the LLM fallback system"""
    print("🧪 Testing LLM Fallback System")
    print("=" * 50)
    
    # Check available providers
    available_providers = llm_handler.get_available_providers()
    print(f"✅ Available providers: {[p.value for p in available_providers]}")
    
    if not available_providers:
        print("❌ No providers available. Please check your API keys.")
        return False
    
    # Test with a simple prompt
    test_prompt = "Rewrite this resume bullet to include AWS and Docker: 'Developed a web application using Python and React.'"
    
    print(f"\n📝 Testing with prompt: {test_prompt}")
    print("-" * 50)
    
    try:
        response = rewrite_with_fallback(test_prompt, max_tokens=200, temperature=0.7)
        current_provider = llm_handler.get_current_provider()
        
        print(f"✅ Success! Used provider: {current_provider}")
        print(f"📄 Response: {response}")
        
        # Show fallback history
        history = llm_handler.get_fallback_history()
        if history:
            print(f"\n📊 Fallback history: {len(history)} attempts")
            for attempt in history[-3:]:  # Last 3 attempts
                print(f"  - {attempt['from_provider']} -> {attempt['to_provider']}: {'✅' if attempt['success'] else '❌'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_provider_configs():
    """Test provider configurations"""
    print("\n🔧 Testing Provider Configurations")
    print("=" * 50)
    
    for provider in llm_handler.provider_priority:
        config = llm_handler.provider_configs[provider]
        status = "✅ Enabled" if config['enabled'] else "❌ Disabled"
        print(f"{provider.value}: {status}")
        
        if config['enabled']:
            print(f"  - Model: {config['default_model']}")
            print(f"  - Max tokens: {config['max_tokens']}")

if __name__ == "__main__":
    # Set up environment variables for testing (if not already set)
    if not os.getenv('OPENAI_API_KEY'):
        print("⚠️  OPENAI_API_KEY not set. Some providers may not be available.")
    
    if not os.getenv('GEMINI_API_KEY'):
        print("⚠️  GEMINI_API_KEY not set. Gemini provider will not be available.")
    
    if not os.getenv('ANTHROPIC_API_KEY'):
        print("⚠️  ANTHROPIC_API_KEY not set. Anthropic provider will not be available.")
    
    print()
    
    # Test configurations
    test_provider_configs()
    
    # Test fallback system
    success = test_fallback_system()
    
    if success:
        print("\n🎉 All tests passed! LLM fallback system is working correctly.")
    else:
        print("\n💥 Some tests failed. Please check your configuration.")
        sys.exit(1) 