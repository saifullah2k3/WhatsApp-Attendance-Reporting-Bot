"""
Configuration management for WhatsApp Bot
Loads environment variables and validates required credentials
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration"""
    
    # Twilio Configuration
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_SID')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
    TWILIO_WHATSAPP_FROM = os.getenv('TWILIO_WHATSAPP_FROM', 'whatsapp:+14155238886')
    
    # Database Configuration
    SQL_SERVER = os.getenv('SQL_SERVER')
    SQL_DATABASE = os.getenv('SQL_DATABASE')
    SQL_USERNAME = os.getenv('SQL_USERNAME')
    SQL_PASSWORD = os.getenv('SQL_PASSWORD')
    SQL_DRIVER = os.getenv('SQL_DRIVER', 'ODBC Driver 18 for SQL Server')
    
    # Flask Configuration
    FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
    FLASK_PORT = int(os.getenv('FLASK_PORT', '5000'))
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Application Settings
    MAX_FILE_SIZE_MB = 25  # Twilio WhatsApp media limit
    ALLOWED_COMMANDS = ['/attendance', '/help']
    
    @classmethod
    def validate(cls):
        """Validate that all required configuration is present"""
        required = [
            ('TWILIO_ACCOUNT_SID', cls.TWILIO_ACCOUNT_SID),
            ('TWILIO_AUTH_TOKEN', cls.TWILIO_AUTH_TOKEN),
            ('TWILIO_WHATSAPP_FROM', cls.TWILIO_WHATSAPP_FROM),
            ('SQL_SERVER', cls.SQL_SERVER),
            ('SQL_DATABASE', cls.SQL_DATABASE),
            ('SQL_USERNAME', cls.SQL_USERNAME),
            ('SQL_PASSWORD', cls.SQL_PASSWORD),
        ]
        
        missing = [name for name, value in required if not value]
        
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
        
        return True
    
    @classmethod
    def get_connection_string(cls):
        """Build SQL Server connection string"""
        return (
            f"DRIVER={{{cls.SQL_DRIVER}}};"
            f"SERVER={cls.SQL_SERVER};"
            f"DATABASE={cls.SQL_DATABASE};"
            f"UID={cls.SQL_USERNAME};"
            f"PWD={cls.SQL_PASSWORD};"
            "Encrypt=yes;"
            "TrustServerCertificate=no;"
            "Connection Timeout=30;"
        )


# Response templates
RESPONSE_TEMPLATES = {
    'welcome': "👋 Welcome to the Attendance Bot!\n\nAvailable commands:\n/attendance <name> <month year> - Get attendance report\n/help - Show this message",
    'help': "📋 *Available Commands:*\n\n/attendance <name> <month year>\nExample: /attendance John Doe January 2024\n\n/help - Show available commands",
    'invalid_command': "❌ Invalid command. Send /help to see available commands.",
    'processing': "⏳ Processing your request...",
    'error': "❌ An error occurred: {error}",
    'no_data': "📭 No attendance records found for {name} in {month_year}.",
    'success': "✅ Attendance report generated for {name} - {month_year}",
}
