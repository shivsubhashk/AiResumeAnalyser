"""
Test script for DeepSeek R1 Local Model

This script tests the local DeepSeek model implementation for resume optimization tasks.
"""

import time
from deepseek_local import (
    get_deepseek_model, 
    generate_with_deepseek,
    rewrite_with_deepseek,
    improve_jd_with_deepseek,
    generate_summary_with_deepseek
)

def test_deepseek_model():
    """Test the DeepSeek local model"""
    print("🚀 Testing DeepSeek R1 Local Model")
    print("=" * 50)
    
    try:
        # Test 1: Basic text generation
        print("\n📝 Test 1: Basic Text Generation")
        print("-" * 30)
        prompt = "Explain what a software engineer does in 2 sentences."
        start_time = time.time()
        response = generate_with_deepseek(prompt, max_new_tokens=100)
        end_time = time.time()
        print(f"Prompt: {prompt}")
        print(f"Response: {response}")
        print(f"Time taken: {end_time - start_time:.2f} seconds")
        
        # Test 2: Resume bullet rewriting
        print("\n📝 Test 2: Resume Bullet Rewriting")
        print("-" * 30)
        bullet = "Developed a web application using Python and React."
        target_skills = ["AWS", "Docker", "CI/CD"]
        start_time = time.time()
        rewritten = rewrite_with_deepseek(bullet, target_skills)
        end_time = time.time()
        print(f"Original: {bullet}")
        print(f"Target skills: {target_skills}")
        print(f"Rewritten: {rewritten}")
        print(f"Time taken: {end_time - start_time:.2f} seconds")
        
        # Test 3: Job description improvement
        print("\n📝 Test 3: Job Description Improvement")
        print("-" * 30)
        jd = "Looking for a software engineer with Python experience."
        start_time = time.time()
        improved = improve_jd_with_deepseek(jd)
        end_time = time.time()
        print(f"Original: {jd}")
        print(f"Improved: {improved}")
        print(f"Time taken: {end_time - start_time:.2f} seconds")
        
        # Test 4: Professional summary generation
        print("\n📝 Test 4: Professional Summary Generation")
        print("-" * 30)
        role = "Data Scientist"
        experience_years = 3
        key_skills = ["Python", "Machine Learning", "SQL", "AWS"]
        start_time = time.time()
        summary = generate_summary_with_deepseek(role, experience_years, key_skills)
        end_time = time.time()
        print(f"Role: {role}")
        print(f"Experience: {experience_years} years")
        print(f"Skills: {key_skills}")
        print(f"Summary: {summary}")
        print(f"Time taken: {end_time - start_time:.2f} seconds")
        
        print("\n✅ All tests completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

def test_model_loading():
    """Test model loading and memory usage"""
    print("\n🔧 Testing Model Loading")
    print("-" * 30)
    
    try:
        # Get model instance
        model = get_deepseek_model()
        print(f"Model initialized: {model.model_name}")
        print(f"Device: {model.device}")
        print(f"Quantization: {model.use_quantization}")
        
        # Test loading
        print("Loading model...")
        start_time = time.time()
        model.load_model()
        end_time = time.time()
        print(f"Model loaded in {end_time - start_time:.2f} seconds")
        print(f"Model loaded: {model.is_loaded}")
        
        # Test unloading
        print("Unloading model...")
        model.unload_model()
        print(f"Model unloaded: {not model.is_loaded}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 DeepSeek R1 Local Model Test Suite")
    print("=" * 50)
    
    # Test model loading first
    test_model_loading()
    
    # Test functionality
    test_deepseek_model()
    
    print("\n🎉 Test suite completed!") 