"""
Main Flask Application for WhatsApp Bot
Handles webhook endpoint and routes incoming messages
"""
from flask import Flask, request, jsonify
from config import Config, RESPONSE_TEMPLATES
from message_handler import MessageHandler
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize message handler
message_handler = MessageHandler()


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'WhatsApp Attendance Bot'
    }), 200


@app.route('/webhook', methods=['POST'])
def webhook():
    """
    Twilio WhatsApp webhook endpoint
    Receives incoming messages and processes them
    """
    try:
        # Get request data
        from_number = request.form.get('From', '')
        message_body = request.form.get('Body', '')
        
        logger.info(f"Received message from {from_number}: {message_body}")
        
        # Validate request (optional but recommended)
        # Note: Uncomment this in production for security
        # signature = request.headers.get('X-Twilio-Signature', '')
        # url = request.url
        # if not message_handler.whatsapp.validate_request(url, request.form, signature):
        #     logger.warning(f"Invalid Twilio signature from {from_number}")
        #     return jsonify({'error': 'Invalid signature'}), 403
        
        # Process message
        message_handler.process_message(from_number, message_body)
        
        # Return 200 OK to Twilio (important: prevents retries)
        return '', 200
        
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        # Still return 200 to prevent Twilio retries
        return '', 200


@app.route('/', methods=['GET'])
def index():
    """Root endpoint - basic info"""
    return jsonify({
        'service': 'WhatsApp Attendance Bot',
        'version': '1.0.0',
        'endpoints': {
            'webhook': '/webhook [POST]',
            'health': '/health [GET]'
        }
    }), 200


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {e}")
    return jsonify({'error': 'Internal server error'}), 500


def main():
    """Main entry point"""
    try:
        # Validate configuration
        logger.info("Validating configuration...")
        Config.validate()
        logger.info("✅ Configuration valid")
        
        # Start Flask server
        logger.info(f"Starting Flask server on {Config.FLASK_HOST}:{Config.FLASK_PORT}")
        logger.info("="*60)
        logger.info("🤖 WhatsApp Attendance Bot is running!")
        logger.info("="*60)
        logger.info(f"Webhook URL: http://{Config.FLASK_HOST}:{Config.FLASK_PORT}/webhook")
        logger.info(f"Health check: http://{Config.FLASK_HOST}:{Config.FLASK_PORT}/health")
        logger.info("="*60)
        
        app.run(
            host=Config.FLASK_HOST,
            port=Config.FLASK_PORT,
            debug=Config.FLASK_DEBUG
        )
        
    except ValueError as e:
        logger.error(f"❌ Configuration error: {e}")
        logger.error("Please check your .env file")
        exit(1)
    except Exception as e:
        logger.error(f"❌ Failed to start server: {e}")
        exit(1)


if __name__ == '__main__':
    main()
