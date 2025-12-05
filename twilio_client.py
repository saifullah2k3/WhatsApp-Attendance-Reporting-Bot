"""
Twilio WhatsApp Integration
Handles sending and receiving WhatsApp messages via Twilio API
"""
from twilio.rest import Client
from twilio.request_validator import RequestValidator
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WhatsAppClient:
    """Twilio WhatsApp messaging client"""
    
    def __init__(self):
        self.client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
        self.from_number = Config.TWILIO_WHATSAPP_FROM
        self.validator = RequestValidator(Config.TWILIO_AUTH_TOKEN)
    
    def send_message(self, to, body):
        """
        Send a text message via WhatsApp
        
        Args:
            to (str): Recipient WhatsApp number (format: whatsapp:+1234567890)
            body (str): Message text
        
        Returns:
            Message SID if successful, None otherwise
        """
        try:
            # Ensure recipient is in WhatsApp format
            if not to.startswith('whatsapp:'):
                to = f'whatsapp:{to}'
            
            message = self.client.messages.create(
                from_=self.from_number,
                body=body,
                to=to
            )
            
            logger.info(f"Message sent to {to}: {message.sid}")
            return message.sid
            
        except Exception as e:
            logger.error(f"Failed to send message to {to}: {e}")
            return None
    
    def send_media(self, to, body, media_url):
        """
        Send a message with media attachment via WhatsApp
        
        Args:
            to (str): Recipient WhatsApp number
            body (str): Message text
            media_url (str): Public URL of media file (must be HTTPS)
        
        Returns:
            Message SID if successful, None otherwise
        """
        try:
            # Ensure recipient is in WhatsApp format
            if not to.startswith('whatsapp:'):
                to = f'whatsapp:{to}'
            
            message = self.client.messages.create(
                from_=self.from_number,
                body=body,
                media_url=[media_url],
                to=to
            )
            
            logger.info(f"Media message sent to {to}: {message.sid}")
            return message.sid
            
        except Exception as e:
            logger.error(f"Failed to send media to {to}: {e}")
            return None
    
    def validate_request(self, url, params, signature):
        """
        Validate that incoming webhook request is from Twilio
        
        Args:
            url (str): Full URL of webhook endpoint
            params (dict): POST parameters from request
            signature (str): X-Twilio-Signature header value
        
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            is_valid = self.validator.validate(url, params, signature)
            
            if not is_valid:
                logger.warning(f"Invalid Twilio signature for URL: {url}")
            
            return is_valid
            
        except Exception as e:
            logger.error(f"Signature validation error: {e}")
            return False
    
    def send_error_message(self, to, error_msg):
        """
        Send formatted error message
        
        Args:
            to (str): Recipient WhatsApp number
            error_msg (str): Error description
        """
        from config import RESPONSE_TEMPLATES
        
        message = RESPONSE_TEMPLATES['error'].format(error=error_msg)
        return self.send_message(to, message)


# Standalone function for testing
def test_send_message():
    """Test sending a WhatsApp message (for manual testing)"""
    Config.validate()
    client = WhatsAppClient()
    
    test_number = Config.TWILIO_WHATSAPP_FROM  # Change to your test number
    test_message = "🤖 Test message from WhatsApp Bot!"
    
    result = client.send_message(test_number, test_message)
    
    if result:
        print(f"✅ Test message sent successfully: {result}")
    else:
        print("❌ Failed to send test message")
    
    return result


if __name__ == "__main__":
    # Quick test when run directly
    print("Testing Twilio WhatsApp client...")
    test_send_message()
