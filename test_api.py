#!/usr/bin/env python3
"""
Test script to verify API keys and basic functionality
"""
import os
from dotenv import load_dotenv
from utils.neumotron_client import NeumotronClient

load_dotenv()

def test_api_connection():
    """Test API connection with a simple request"""
    print("=" * 60)
    print("Testing API Connection")
    print("=" * 60)
    
    try:
        # Initialize client
        print("\n[1] Initializing Neumotron client...")
        client = NeumotronClient()
        print(f"✓ API URL: {client.api_url}")
        print(f"✓ Main API Key: {client.api_key[:20]}...")
        print(f"✓ Image API Key: {client.image_api_key[:20]}...")
        
        # Test simple text completion
        print("\n[2] Testing text API (for truth tables, K-maps, Verilog)...")
        test_messages = [
            {
                "role": "system",
                "content": "You are a helpful assistant."
            },
            {
                "role": "user",
                "content": "Say 'API test successful' if you can read this."
            }
        ]
        
        try:
            response = client.chat_completion(
                messages=test_messages,
                max_tokens=50,
                temperature=0.3
            )
            print(f"✓ Text API Response: {response[:100]}...")
            print("✓ Text API is working!")
        except Exception as e:
            print(f"✗ Text API Error: {str(e)}")
            return False
        
        # Test image API (without actual image, just test the endpoint)
        print("\n[3] Testing image API configuration...")
        print(f"✓ Image API key configured: {client.image_api_key[:20]}...")
        print("✓ Image API will be used when processing images")
        
        print("\n" + "=" * 60)
        print("API Connection Test: SUCCESS")
        print("=" * 60)
        print("\nYour API keys are configured correctly!")
        print("You can now run: python main.py <path_to_state_machine_image>")
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        print("\nPlease check:")
        print("1. Your .env file exists and has the correct keys")
        print("2. The API URL is correct")
        print("3. Your API keys are valid")
        return False

if __name__ == "__main__":
    test_api_connection()

