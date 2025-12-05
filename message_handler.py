"""
WhatsApp Message Handler
Processes incoming messages and orchestrates responses
"""
import re
import logging
from config import RESPONSE_TEMPLATES
from database import AttendanceDatabase
from twilio_client import WhatsAppClient
from app import generate_html_table, build_pdf
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MessageHandler:
    """Handles WhatsApp message processing and routing"""
    
    def __init__(self):
        self.db = AttendanceDatabase()
        self.whatsapp = WhatsAppClient()
    
    def process_message(self, from_number, message_body):
        """
        Process incoming WhatsApp message and generate response
        
        Args:
            from_number (str): Sender's WhatsApp number
            message_body (str): Message text
        
        Returns:
            str: Response message
        """
        try:
            message_body = message_body.strip()
            logger.info(f"Processing message from {from_number}: {message_body}")
            
            # Route to appropriate handler
            if message_body.lower().startswith('/attendance'):
                return self.handle_attendance_request(from_number, message_body)
            elif message_body.lower() == '/help':
                return self.handle_help(from_number)
            elif message_body.lower() in ['hi', 'hello', 'hey', 'start']:
                return self.handle_welcome(from_number)
            else:
                return self.handle_invalid_command(from_number)
                
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            error_msg = RESPONSE_TEMPLATES['error'].format(error=str(e))
            self.whatsapp.send_message(from_number, error_msg)
            return error_msg
    
    def handle_attendance_request(self, from_number, message):
        """
        Handle /attendance command
        Format: /attendance <name> <month year>
        Example: /attendance John Doe January 2024
        """
        try:
            # Send processing message
            self.whatsapp.send_message(from_number, RESPONSE_TEMPLATES['processing'])
            
            # Parse command
            parsed = self.parse_attendance_command(message)
            
            if not parsed:
                error_msg = "❌ Invalid format. Use: /attendance <name> <month year>\nExample: /attendance John Doe January 2024"
                self.whatsapp.send_message(from_number, error_msg)
                return error_msg
            
            name, month_year = parsed
            
            # Query database
            logger.info(f"Fetching attendance for {name} - {month_year}")
            records = self.db.get_attendance_records(name, month_year)
            
            if not records:
                no_data_msg = RESPONSE_TEMPLATES['no_data'].format(
                    name=name, 
                    month_year=month_year
                )
                self.whatsapp.send_message(from_number, no_data_msg)
                return no_data_msg
            
            # Get summary
            summary = self.db.get_employee_summary(name, month_year)
            
            # Generate PDF
            pdf_filename = build_pdf(records, summary, name, month_year)
            logger.info(f"Generated PDF: {pdf_filename}")
            
            # Generate HTML for inline viewing (optional)
            html_content = generate_html_table(records)
            
            # Send success message
            success_msg = RESPONSE_TEMPLATES['success'].format(
                name=name,
                month_year=month_year
            )
            
            # Format summary for message
            summary_text = "\n".join([f"{k}: {v}" for k, v in summary.items()])
            full_message = f"{success_msg}\n\n📊 *Summary:*\n{summary_text}\n\n📄 PDF report attached below."
            
            self.whatsapp.send_message(from_number, full_message)
            
            # Note: Sending PDF via WhatsApp requires the file to be accessible via public URL
            # For now, we'll inform the user that the PDF is generated
            # In production, you'd upload to cloud storage (S3, Azure Blob) and send the URL
            
            pdf_path = os.path.abspath(pdf_filename)
            info_msg = f"✅ Report generated successfully!\n\n📁 File: {pdf_filename}\n\n💡 To receive the PDF via WhatsApp, please set up a public file hosting solution."
            self.whatsapp.send_message(from_number, info_msg)
            
            return success_msg
            
        except Exception as e:
            logger.error(f"Error handling attendance request: {e}")
            error_msg = f"❌ Failed to generate report: {str(e)}"
            self.whatsapp.send_message(from_number, error_msg)
            return error_msg
    
    def handle_help(self, from_number):
        """Send help message"""
        self.whatsapp.send_message(from_number, RESPONSE_TEMPLATES['help'])
        return RESPONSE_TEMPLATES['help']
    
    def handle_welcome(self, from_number):
        """Send welcome message"""
        self.whatsapp.send_message(from_number, RESPONSE_TEMPLATES['welcome'])
        return RESPONSE_TEMPLATES['welcome']
    
    def handle_invalid_command(self, from_number):
        """Handle unrecognized commands"""
        self.whatsapp.send_message(from_number, RESPONSE_TEMPLATES['invalid_command'])
        return RESPONSE_TEMPLATES['invalid_command']
    
    def parse_attendance_command(self, message):
        """
        Parse attendance command to extract name and month/year
        
        Args:
            message (str): Full message text
        
        Returns:
            tuple: (name, month_year) or None if invalid
        """
        try:
            # Remove /attendance prefix
            parts = message.replace('/attendance', '').strip()
            
            # Try to parse: /attendance John Doe January 2024
            # Pattern: name (multiple words possible) + month + year
            pattern = r'(.+?)\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})'
            match = re.search(pattern, parts, re.IGNORECASE)
            
            if match:
                name = match.group(1).strip()
                month = match.group(2).capitalize()
                year = match.group(3)
                month_year = f"{month} {year}"
                return (name, month_year)
            
            # Alternative: Try simpler split (last two words are month and year)
            words = parts.split()
            if len(words) >= 3:
                # Assume last 2 words are month and year
                month = words[-2].capitalize()
                year = words[-1]
                name = ' '.join(words[:-2])
                month_year = f"{month} {year}"
                return (name, month_year)
            
            return None
            
        except Exception as e:
            logger.error(f"Error parsing attendance command: {e}")
            return None


# Standalone function for testing
def test_message_handler():
    """Test message handler (for manual testing)"""
    handler = MessageHandler()
    
    test_messages = [
        "hi",
        "/help",
        "/attendance John Doe January 2024",
        "invalid command"
    ]
    
    for msg in test_messages:
        print(f"\nTesting: {msg}")
        response = handler.process_message("whatsapp:+1234567890", msg)
        print(f"Response: {response}")


if __name__ == "__main__":
    print("Testing message handler...")
    test_message_handler()
