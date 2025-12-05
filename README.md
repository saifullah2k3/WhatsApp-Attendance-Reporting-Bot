# WhatsApp Attendance Bot

A Flask-based WhatsApp bot that provides attendance reports via Twilio WhatsApp API.

## Features

- 📱 WhatsApp interface for attendance queries
- 📊 Automated PDF and HTML report generation
- 🗄️ Azure SQL Database integration
- 🔐 Secure credential management via environment variables
- 🌐 ngrok tunnel support for local development

## Architecture

```
├── main.py              # Flask application with webhook endpoint
├── config.py            # Configuration management
├── database.py          # Azure SQL database operations
├── twilio_client.py     # Twilio WhatsApp integration
├── message_handler.py   # Message processing and routing
├── app.py               # PDF/HTML report generation
├── test_webhook.py      # Testing utilities
└── run_ngrok.ps1        # Deployment script
```

## Setup

### 1. Install Dependencies

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure Environment

Ensure your `.env` file contains:

```env
# Twilio Credentials
TWILIO_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886

# Azure SQL Database
SQL_SERVER=your_server.database.windows.net,1433
SQL_DATABASE=your_database_name
SQL_USERNAME=your_username
SQL_PASSWORD=your_password
SQL_DRIVER=ODBC Driver 18 for SQL Server

# ngrok
NGROK_AUTHTOKEN=your_ngrok_token
```

### 3. Test Database Connection

```powershell
python -c "from database import test_connection; test_connection()"
```

### 4. Run the Bot

**Option A: Local Development (Manual)**

```powershell
# Terminal 1: Start Flask server
python main.py

# Terminal 2: Test webhook locally
python test_webhook.py
```

**Option B: Public Deployment (Automatic)**

```powershell
# Starts Flask + ngrok automatically
.\run_ngrok.ps1
```

This will:
- Start Flask server on port 5000
- Create ngrok tunnel
- Display webhook URL for Twilio configuration

### 5. Configure Twilio Webhook

1. Copy the webhook URL from ngrok output
2. Go to [Twilio Console](https://console.twilio.com/)
3. Navigate to: **Messaging > Try it out > Send a WhatsApp message**
4. Under "Sandbox settings", set **"When a message comes in"** to:
   ```
   https://your-ngrok-url.ngrok.io/webhook
   ```

## Usage

Send WhatsApp messages to your Twilio sandbox number:

- **Get Started**: `hi` or `hello`
- **Help**: `/help`
- **Attendance Report**: `/attendance John Doe January 2024`

## API Endpoints

- `GET /` - Service information
- `GET /health` - Health check
- `POST /webhook` - Twilio WhatsApp webhook

## Commands

| Command | Example | Description |
|---------|---------|-------------|
| `/help` | `/help` | Show available commands |
| `/attendance` | `/attendance John Doe January 2024` | Generate attendance report |

## Database Schema

Expected table structure (adjust queries in `database.py` to match your schema):

```sql
CREATE TABLE AttendanceRecords (
    EmployeeID VARCHAR(50),
    Name VARCHAR(100),
    Date DATE,
    ClockIn TIME,
    ClockOut TIME,
    LateIn VARCHAR(10),
    EarlyOut VARCHAR(10),
    Absence VARCHAR(10),
    Department VARCHAR(50)
);
```

## Testing

```powershell
# Test database connection
python database.py

# Test Twilio client
python twilio_client.py

# Test message handler
python message_handler.py

# Test webhook endpoint
python test_webhook.py
```

## Troubleshooting

### Flask won't start
- Check if port 5000 is already in use
- Verify all environment variables are set

### Database connection fails
- Verify SQL Server credentials
- Check firewall rules (Azure allows your IP)
- Ensure ODBC Driver 18 is installed

### Twilio webhook not working
- Verify ngrok tunnel is active
- Check webhook URL in Twilio console
- Enable signature validation in production

### PDF not sending
- Currently PDFs are generated locally
- For production, upload to cloud storage (Azure Blob/S3)
- Send public URL via WhatsApp media message

## Production Deployment

For production deployment:

1. Deploy Flask app to cloud (Azure App Service, AWS, Heroku)
2. Remove ngrok dependency
3. Enable Twilio signature validation (uncomment in `main.py`)
4. Set up cloud storage for PDF files
5. Configure proper logging and monitoring
6. Use production WSGI server (gunicorn, waitress)

## License

MIT
