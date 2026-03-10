#!/usr/bin/env python3
"""
Example usage of Workplace Request Management System
Demonstrates:
- Nila Chatbot (text, image analysis)
- Code Quality Checker
- Request creation and tracking
"""

import asyncio
import httpx
import json
from base64 import b64encode

# Configuration
BACKEND_URL = "http://localhost:8000/api/v1"
DEMO_TOKEN = "your_jwt_token_here"  # Set after login


async def example_nila_chat():
    """Example: Chat with Nila"""
    print("\n" + "="*60)
    print("EXAMPLE 1: NILA CHATBOT - TEXT CHAT")
    print("="*60)
    
    async with httpx.AsyncClient() as client:
        # Example 1: Ask Nila about creating a request
        message = "I need system access for email and VPN"
        print(f"\n📌 User: {message}")
        
        response = await client.post(
            f"{BACKEND_URL}/nila/chat",
            json={"message": message, "user_id": "user123"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n🤖 Nila: {result['reply']}")
            print(f"📍 Intent: {result['intent']}")
            print(f"😊 Emotion: {result['avatar_emotion']}")
            if result.get('suggested_action'):
                print(f"💡 Next Step: {result['suggested_action']['hint']}")
        else:
            print(f"❌ Error: {response.text}")


async def example_image_analysis():
    """Example: Image analysis with Nila"""
    print("\n" + "="*60)
    print("EXAMPLE 2: NILA IMAGE RECOGNITION")
    print("="*60)
    
    # Create a dummy image (just for demo)
    dummy_image = b"\x89PNG\r\n\x1a\n"  # PNG header
    image_b64 = b64encode(dummy_image).decode()
    
    print("\n📸 Sending image for analysis...")
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BACKEND_URL}/nila/image-analyze",
            json={"image_base64": image_b64, "user_id": "user123"},
            timeout=30.0
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('status') == 'success':
                print(f"\n🤖 Nila: {result['nila_response']}")
                print(f"\n📋 Analysis:")
                print(f"  Issue: {result['analysis']['issue']}")
                print(f"  Request Type: {result['analysis']['request_type']}")
                print(f"  Priority: {result['analysis']['priority']}")
                print(f"\n✅ Form Pre-filled with:")
                for key, value in result['suggested_form_data'].items():
                    print(f"  - {key}: {value}")
        else:
            print(f"❌ Error: {response.text}")


async def example_code_quality():
    """Example: Code Quality Checker"""
    print("\n" + "="*60)
    print("EXAMPLE 3: CODE QUALITY CHECKER")
    print("="*60)
    
    # Example 1: Inefficient code
    bad_code = """
import requests

def process_users(user_list):
    for i in range(len(user_list)):
        print(user_list[i])
        response = requests.get(f"https://api.example.com/user/{user_list[i]['id']}")
        
def login(username, password):
    api_key = "sk-1234567890abcdef"
    token = requests.post("https://api.example.com/auth", data={
        "user": username,
        "pass": password
    })
    return token
"""
    
    print("\n🔍 Analyzing Python code for quality issues...")
    print("Code sample:")
    print("-" * 40)
    print(bad_code[:200] + "...")
    print("-" * 40)
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BACKEND_URL}/quality/analyze",
            json={"code": bad_code, "file_name": "example.py"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n📊 Quality Analysis Results:")
            print(f"  Overall Score: {result['quality_score']}/100")
            print(f"  Critical Issues: {result['issues_critical']}")
            print(f"  Major Issues: {result['issues_major']}")
            print(f"  Minor Issues: {result['issues_minor']}")
            
            print(f"\n🚨 Issues Found ({result['issues_count']} total):")
            for i, issue in enumerate(result['issues'][:5], 1):
                print(f"\n  {i}. [{issue['severity']}] {issue['type']}")
                print(f"     Message: {issue['message']}")
                if issue.get('suggestion'):
                    print(f"     💡 Suggestion: {issue['suggestion']}")
        else:
            print(f"❌ Error: {response.text}")


async def example_create_request():
    """Example: Create a request"""
    print("\n" + "="*60)
    print("EXAMPLE 4: CREATE REQUEST")
    print("="*60)
    
    request_data = {
        "type": "System Access",
        "description": "Need email and VPN access",
        "justification": "New employee in engineering team",
        "priority": "High",
        "requested_date": "2026-03-15"
    }
    
    print(f"\n📝 Creating request...")
    print(f"  Type: {request_data['type']}")
    print(f"  Description: {request_data['description']}")
    print(f"  Priority: {request_data['priority']}")
    
    async with httpx.AsyncClient() as client:
        headers = {"Authorization": f"Bearer {DEMO_TOKEN}"}
        response = await client.post(
            f"{BACKEND_URL}/requests",
            json=request_data,
            headers=headers
        )
        
        if response.status_code == 201:
            result = response.json()
            print(f"\n✅ Request Created!")
            print(f"  ID: {result.get('id')}")
            print(f"  Status: {result.get('status')}")
            print(f"  Due Date: {result.get('due_date')}")
        elif response.status_code == 401:
            print(f"\n❌ Not authenticated. Run `/api/v1/auth/login` first to get a token.")
        else:
            print(f"❌ Error: {response.status_code}")


async def example_get_nila_info():
    """Example: Get Nila information"""
    print("\n" + "="*60)
    print("EXAMPLE 5: NILA CAPABILITIES")
    print("="*60)
    
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BACKEND_URL}/nila/info")
        
        if response.status_code == 200:
            nila = response.json()
            print(f"\n🤖 Nila Information:")
            print(f"  Name: {nila['name']}")
            print(f"  Version: {nila['version']}")
            print(f"  Description: {nila['description']}")
            print(f"\n📋 Capabilities:")
            for cap in nila['capabilities']:
                print(f"  • {cap}")
            print(f"\n🔧 Supported Intents:")
            for intent in nila['supported_intents']:
                print(f"  • {intent}")
        else:
            print(f"❌ Error: {response.text}")


async def example_health_check():
    """Example: Health checks"""
    print("\n" + "="*60)
    print("EXAMPLE 0: HEALTH CHECKS")
    print("="*60)
    
    async with httpx.AsyncClient() as client:
        # Backend health
        print("\n🏥 Backend Health:")
        response = await client.get(f"{BACKEND_URL}/health" if BACKEND_URL.endswith("/api/v1") else f"{BACKEND_URL[:-7]}/health")
        if response.status_code == 200:
            print(f"  ✅ Backend: {response.json().get('status', 'OK')}")
        else:
            print(f"  ❌ Backend: Unreachable")
        
        # Nila health
        print("\n🤖 Nila Health:")
        response = await client.get(f"{BACKEND_URL}/nila/health")
        if response.status_code == 200:
            health = response.json()
            print(f"  ✅ Nila: {health.get('status')}")
            print(f"  LLM Configured: {health.get('llm_configured')}")
        else:
            print(f"  ❌ Nila: Unreachable")
        
        # Code Quality health
        print("\n📊 Code Quality Health:")
        response = await client.get(f"{BACKEND_URL}/quality/health")
        if response.status_code == 200:
            health = response.json()
            print(f"  ✅ Code Quality: {health.get('status')}")
        else:
            print(f"  ❌ Code Quality: Unreachable")


async def main():
    """Run all examples"""
    print("\n" + "="*60)
    print("WORKPLACE REQUEST MANAGEMENT SYSTEM")
    print("Example Usage Demonstration")
    print("="*60)
    
    try:
        # Check health first
        await example_health_check()
        
        # Run examples
        await example_nila_chat()
        await example_image_analysis()
        await example_code_quality()
        await example_get_nila_info()
        
        # Create request (requires authentication)
        # await example_create_request()
        
        print("\n" + "="*60)
        print("✅ All examples completed!")
        print("="*60)
        print("\nNext steps:")
        print("1. Start the backend: cd workplace-ai/backend && uvicorn app.main:app --reload")
        print("2. Start the frontend: cd workplace-ai/frontend && python main.py")
        print("3. Access frontend at: http://localhost:8080")
        print("4. Test API at: http://localhost:8000/docs")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure backend is running on localhost:8000")


if __name__ == "__main__":
    asyncio.run(main())
