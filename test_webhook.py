"""
Test Webhook Endpoint
Simulates Twilio WhatsApp messages for local testing
"""
import requests
import json


def test_webhook_local(port=5000):
    """Test webhook endpoint locally"""
    
    url = f"http://localhost:{port}/webhook"
    
    # Simulate Twilio webhook POST data
    test_messages = [
        {
            'From': 'whatsapp:+1234567890',
            'Body': 'hi'
        },
        {
            'From': 'whatsapp:+1234567890',
            'Body': '/help'
        },
        {
            'From': 'whatsapp:+1234567890',
            'Body': '/attendance John Doe January 2024'
        }
    ]
    
    print("Testing webhook endpoint...")
    print(f"Target URL: {url}")
    print("="*60)
    
    for i, data in enumerate(test_messages, 1):
        print(f"\nTest {i}: {data['Body']}")
        print("-"*60)
        
        try:
            response = requests.post(url, data=data)
            
            if response.status_code == 200:
                print(f"✅ Status: {response.status_code} OK")
            else:
                print(f"❌ Status: {response.status_code}")
                print(f"Response: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection failed. Is the Flask server running?")
            print("   Run: python main.py")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "="*60)
    print("Testing complete!")


def test_health_check(port=5000):
    """Test health check endpoint"""
    
    url = f"http://localhost:{port}/health"
    
    print("\nTesting health check endpoint...")
    print(f"Target URL: {url}")
    
    try:
        response = requests.get(url)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Status: {response.status_code} OK")
            print(f"Response: {json.dumps(data, indent=2)}")
        else:
            print(f"❌ Status: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed. Is the Flask server running?")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    print("🧪 WhatsApp Bot Webhook Tester")
    print("="*60)
    
    # Test health check first
    test_health_check()
    
    # Test webhook
    print("\n")
    test_webhook_local()
