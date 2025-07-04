#!/usr/bin/env python3
"""
Simple test script for AI service components
"""

def test_imports():
    """Test that all modules can be imported"""
    try:
        print("Testing imports...")
        from embed_model import get_embeddings
        from ner_model import extract_entities
        from keyphrase_model import extract_keyphrases
        from similarity import compute_similarity, calculate_ats_score
        print("✅ All imports successful")
        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_embed_model():
    """Test embedding model"""
    try:
        print("Testing embedding model...")
        from embed_model import get_embeddings
        
        # Test single text
        result = get_embeddings("Hello world")
        if result.get('embeddings') and len(result['embeddings']) > 0:
            print(f"✅ Embedding model works - dimension: {result.get('dimension')}")
            return True
        else:
            print("❌ No embeddings generated")
            return False
    except Exception as e:
        print(f"❌ Embedding test failed: {e}")
        return False

def test_ner_model():
    """Test NER model"""
    try:
        print("Testing NER model...")
        from ner_model import extract_entities
        
        text = "John Smith works at Google as a Software Engineer"
        result = extract_entities(text)
        
        if result.get('entities'):
            print(f"✅ NER model works - found {result.get('total_entities')} entities")
            return True
        else:
            print("❌ No entities extracted")
            return False
    except Exception as e:
        print(f"❌ NER test failed: {e}")
        return False

def test_keyphrase_model():
    """Test keyphrase extraction"""
    try:
        print("Testing keyphrase extraction...")
        from keyphrase_model import extract_keyphrases
        
        text = "Machine learning engineer with experience in Python and deep learning"
        result = extract_keyphrases(text)
        
        if result.get('keyphrases'):
            print(f"✅ Keyphrase extraction works - found {result.get('total_keyphrases')} keyphrases")
            return True
        else:
            print("❌ No keyphrases extracted")
            return False
    except Exception as e:
        print(f"❌ Keyphrase test failed: {e}")
        return False

def test_similarity():
    """Test similarity computation"""
    try:
        print("Testing similarity computation...")
        from similarity import compute_similarity
        
        resume_sentences = ["I am a software engineer", "I have 5 years of experience"]
        jd_sentences = ["We need a software engineer", "Experience with Java required"]
        
        result = compute_similarity(resume_sentences, jd_sentences)
        
        if result.get('similarity_scores'):
            print(f"✅ Similarity computation works - average: {result.get('average_similarity', 0):.3f}")
            return True
        else:
            print("❌ No similarity scores computed")
            return False
    except Exception as e:
        print(f"❌ Similarity test failed: {e}")
        return False

def test_ats_score():
    """Test ATS score calculation"""
    try:
        print("Testing ATS score calculation...")
        from similarity import calculate_ats_score
        
        resume_text = "Software Engineer with 5 years experience in Java and Spring Boot"
        jd_text = "We are looking for a Java developer with Spring Boot experience"
        
        result = calculate_ats_score(resume_text, jd_text)
        
        if result.get('ats_score') is not None:
            print(f"✅ ATS score calculation works - score: {result.get('ats_score'):.1f}%")
            return True
        else:
            print("❌ No ATS score calculated")
            return False
    except Exception as e:
        print(f"❌ ATS score test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing AI Service Components")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_embed_model,
        test_ner_model,
        test_keyphrase_model,
        test_similarity,
        test_ats_score
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! AI service is ready to use.")
    else:
        print("⚠️  Some tests failed. Check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    main() 