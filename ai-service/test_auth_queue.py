#!/usr/bin/env python3
"""
Test script for authentication system and queue functionality
"""

import requests
import json
import time
import base64

def test_auth_and_queue():
    """Test the complete authentication and queue system"""
    
    base_url = "http://localhost:8000"
    
    print("🔐 **Testing Authentication & Queue System**")
    print("=" * 60)
    
    # Test data
    test_user = {
        "email": "test@example.com",
        "password": "testpassword123"
    }
    
    test_resume = """
    SUMMARY
    Experienced Python developer with 3 years of experience in web development.
    
    SKILLS
    Python, JavaScript, HTML, CSS
    
    EXPERIENCE
    Developed web applications using Python and Django.
    Built responsive user interfaces with React and JavaScript.
    Collaborated with cross-functional teams to deliver projects on time.
    
    PROJECTS
    E-commerce platform built with Django and PostgreSQL.
    Portfolio website using React and Node.js.
    
    EDUCATION
    Bachelor's degree in Computer Science from XYZ University.
    """
    
    test_jd = """
    We are looking for a Full Stack Developer with expertise in:
    - Python programming
    - React and JavaScript
    - AWS cloud services
    - Docker containerization
    - PostgreSQL database management
    - RESTful API development
    
    The ideal candidate should have experience with:
    - Microservices architecture
    - CI/CD pipelines
    - Agile development methodologies
    """
    
    # Step 1: Register a new user
    print("\n1️⃣ **Registering new user...**")
    register_response = requests.post(
        f"{base_url}/auth/register",
        json={
            "email": test_user["email"],
            "password": test_user["password"],
            "plan": "free"  # Start with free plan
        }
    )
    
    if register_response.status_code == 200:
        register_data = register_response.json()
        if register_data.get("success"):
            print("✅ User registered successfully!")
            print(f"   User ID: {register_data['user']['id']}")
            print(f"   Plan: {register_data['user']['plan']}")
            token = register_data["token"]
        else:
            print(f"❌ Registration failed: {register_data.get('error')}")
            return
    else:
        print(f"❌ Registration request failed: {register_response.status_code}")
        return
    
    # Step 2: Login user
    print("\n2️⃣ **Logging in user...**")
    login_response = requests.post(
        f"{base_url}/auth/login",
        json=test_user
    )
    
    if login_response.status_code == 200:
        login_data = login_response.json()
        if login_data.get("success"):
            print("✅ User logged in successfully!")
            token = login_data["token"]
        else:
            print(f"❌ Login failed: {login_data.get('error')}")
            return
    else:
        print(f"❌ Login request failed: {login_response.status_code}")
        return
    
    # Step 3: Verify token
    print("\n3️⃣ **Verifying token...**")
    headers = {"Authorization": f"Bearer {token}"}
    verify_response = requests.get(f"{base_url}/auth/verify", headers=headers)
    
    if verify_response.status_code == 200:
        verify_data = verify_response.json()
        if verify_data.get("success"):
            print("✅ Token verified successfully!")
            user_stats = verify_data.get("stats", {})
            print(f"   Plan: {user_stats.get('plan')}")
            print(f"   Usage: {user_stats.get('current_usage')}/{user_stats.get('monthly_limit')}")
        else:
            print(f"❌ Token verification failed: {verify_data.get('error')}")
            return
    else:
        print(f"❌ Token verification request failed: {verify_response.status_code}")
        return
    
    # Step 4: Test free user queue processing
    print("\n4️⃣ **Testing free user queue processing...**")
    
    # Test resume optimization (should be queued for free users)
    optimize_response = requests.post(
        f"{base_url}/optimize-resume",
        json={
            "resume_text": test_resume,
            "job_description": test_jd
        },
        headers=headers
    )
    
    if optimize_response.status_code == 200:
        optimize_data = optimize_response.json()
        if optimize_data.get("success"):
            processing_type = optimize_data.get("processing_type")
            print(f"✅ Resume optimization request successful!")
            print(f"   Processing type: {processing_type}")
            
            if processing_type == "queued":
                request_id = optimize_data.get("request_id")
                print(f"   Request ID: {request_id}")
                
                # Step 5: Check queue status
                print("\n5️⃣ **Checking queue status...**")
                status_response = requests.get(
                    f"{base_url}/queue/status/{request_id}",
                    headers=headers
                )
                
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    if status_data.get("success"):
                        status = status_data["status"]
                        print(f"✅ Queue status retrieved!")
                        print(f"   Status: {status['status']}")
                        print(f"   Created: {status['created_at']}")
                        
                        # Wait for processing to complete
                        print("\n6️⃣ **Waiting for processing to complete...**")
                        max_wait = 60  # Wait up to 60 seconds
                        wait_time = 0
                        
                        while wait_time < max_wait:
                            time.sleep(5)
                            wait_time += 5
                            
                            status_response = requests.get(
                                f"{base_url}/queue/status/{request_id}",
                                headers=headers
                            )
                            
                            if status_response.status_code == 200:
                                status_data = status_response.json()
                                if status_data.get("success"):
                                    status = status_data["status"]
                                    current_status = status['status']
                                    print(f"   Current status: {current_status}")
                                    
                                    if current_status == "completed":
                                        print("✅ Processing completed!")
                                        result = status.get("result", {})
                                        if result.get("success"):
                                            print("   Result: Success")
                                        else:
                                            print(f"   Result: {result.get('error', 'Unknown error')}")
                                        break
                                    elif current_status == "failed":
                                        print(f"❌ Processing failed: {status.get('error', 'Unknown error')}")
                                        break
                                    elif current_status == "cancelled":
                                        print("❌ Processing was cancelled")
                                        break
                        
                        if wait_time >= max_wait:
                            print("⏰ Processing timeout - request may still be in progress")
                    else:
                        print(f"❌ Failed to get queue status: {status_data.get('error')}")
                else:
                    print(f"❌ Queue status request failed: {status_response.status_code}")
            else:
                print("   Result received instantly (paid user)")
        else:
            print(f"❌ Resume optimization failed: {optimize_data.get('error')}")
    else:
        print(f"❌ Resume optimization request failed: {optimize_response.status_code}")
    
    # Step 6: Test user requests list
    print("\n7️⃣ **Testing user requests list...**")
    requests_response = requests.get(f"{base_url}/queue/user-requests", headers=headers)
    
    if requests_response.status_code == 200:
        requests_data = requests_response.json()
        if requests_data.get("success"):
            user_requests = requests_data.get("requests", [])
            print(f"✅ User requests retrieved!")
            print(f"   Total requests: {len(user_requests)}")
            
            for i, req in enumerate(user_requests[:3]):  # Show first 3
                print(f"   Request {i+1}: {req['request_type']} - {req['status']}")
        else:
            print(f"❌ Failed to get user requests: {requests_data.get('error')}")
    else:
        print(f"❌ User requests request failed: {requests_response.status_code}")
    
    # Step 7: Test plan upgrade
    print("\n8️⃣ **Testing plan upgrade...**")
    upgrade_response = requests.post(
        f"{base_url}/auth/update-plan",
        json={"plan": "paid"},
        headers=headers
    )
    
    if upgrade_response.status_code == 200:
        upgrade_data = upgrade_response.json()
        if upgrade_data.get("success"):
            print("✅ Plan upgraded successfully!")
            print(f"   New plan: {upgrade_data['user']['plan']}")
            
            # Test instant processing for paid user
            print("\n9️⃣ **Testing paid user instant processing...**")
            instant_response = requests.post(
                f"{base_url}/enhanced-ats-score",
                json={
                    "resume_text": test_resume,
                    "jd_text": test_jd
                },
                headers=headers
            )
            
            if instant_response.status_code == 200:
                instant_data = instant_response.json()
                if instant_data.get("success"):
                    processing_type = instant_data.get("processing_type")
                    print(f"✅ ATS analysis successful!")
                    print(f"   Processing type: {processing_type}")
                    
                    if processing_type == "instant":
                        result = instant_data.get("data", {})
                        score = result.get("overall_ats_score", 0)
                        print(f"   ATS Score: {score:.1f}%")
                    else:
                        print("   Result was queued (unexpected for paid user)")
                else:
                    print(f"❌ ATS analysis failed: {instant_data.get('error')}")
            else:
                print(f"❌ ATS analysis request failed: {instant_response.status_code}")
        else:
            print(f"❌ Plan upgrade failed: {upgrade_data.get('error')}")
    else:
        print(f"❌ Plan upgrade request failed: {upgrade_response.status_code}")
    
    # Step 8: Test usage limits
    print("\n🔟 **Testing usage limits...**")
    stats_response = requests.get(f"{base_url}/auth/stats", headers=headers)
    
    if stats_response.status_code == 200:
        stats_data = stats_response.json()
        if stats_data.get("success"):
            stats = stats_data.get("stats", {})
            print("✅ User stats retrieved!")
            print(f"   Current usage: {stats.get('current_usage')}")
            print(f"   Monthly limit: {stats.get('monthly_limit')}")
            print(f"   Remaining: {stats.get('remaining_requests')}")
        else:
            print(f"❌ Failed to get user stats: {stats_data.get('error')}")
    else:
        print(f"❌ User stats request failed: {stats_response.status_code}")
    
    print("\n" + "=" * 60)
    print("🎉 **Authentication & Queue System Test Complete!**")
    print("=" * 60)

if __name__ == "__main__":
    test_auth_and_queue() 