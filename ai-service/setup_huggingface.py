#!/usr/bin/env python3
"""
HuggingFace Setup Helper

This script helps you set up and test HuggingFace integration with the LLM fallback system.
"""

import os
import sys

def setup_huggingface():
    """Guide user through HuggingFace setup"""
    print("🤗 HuggingFace Setup Guide")
    print("=" * 40)
    
    print("\n📋 Steps to get your HuggingFace API key:")
    print("1. Go to: https://huggingface.co/settings/tokens")
    print("2. Click 'New token'")
    print("3. Give it a name (e.g., 'resume-optimizer')")
    print("4. Select 'Read' role")
    print("5. Copy the generated token")
    
    print("\n💡 Benefits of HuggingFace:")
    print("✅ Free inference API calls for many models")
    print("✅ Access to thousands of open-source models")
    print("✅ No credit card required for basic usage")
    print("✅ Great for development and testing")
    
    print("\n🔧 To add your API key:")
    print("1. Add to your ~/.zshrc:")
    print("   export HUGGINGFACE_API_KEY='your-token-here'")
    print("2. Or add to start_with_keys.sh:")
    print("   export HUGGINGFACE_API_KEY='your-token-here'")
    
    print("\n🧪 To test HuggingFace:")
    print("1. Set your API key")
    print("2. Run: python test_fallback.py")
    print("3. Check if HuggingFace appears in available providers")

def test_huggingface_models():
    """Test available HuggingFace models"""
    print("\n🎯 Popular HuggingFace Models for Text Generation:")
    print("-" * 50)
    
    models = [
        "microsoft/DialoGPT-medium",
        "gpt2",
        "distilgpt2", 
        "EleutherAI/gpt-neo-125M",
        "microsoft/DialoGPT-small",
        "facebook/opt-125m"
    ]
    
    for model in models:
        print(f"• {model}")
    
    print("\n💡 These models are available through HuggingFace Inference API")
    print("   and work well for text generation tasks like resume rewriting.")

if __name__ == "__main__":
    setup_huggingface()
    test_huggingface_models()
    
    print("\n🚀 Ready to add HuggingFace to your fallback system!")
    print("   Just get your API key and add it to the environment variables.") 