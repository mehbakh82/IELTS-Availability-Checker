# IELTS Exam Availability Monitor

An automated monitoring tool that continuously checks for available IELTS exam slots on [irsafam.org](https://irsafam.org) and sends notifications when slots become available. Perfect for those who need to book IELTS exams quickly before slots fill up.

## Features

- **Continuous Monitoring**: Automatically checks for available exam slots at configurable intervals
- **Multiple Notification Methods**:
  - Console notifications (enabled by default)
  - Desktop notifications (macOS)
  - Email notifications (configurable)
- **Detailed Slot Information**: Displays date (English and Persian), time, location, exam type, and direct booking links
- **Smart Tracking**: Tracks seen slots to avoid duplicate notifications
- **Comprehensive Logging**: All activity is logged to `ielts_monitor.log` for debugging and history
- **Easy Configuration**: Simple JSON-based configuration file

## Requirements

- Python 3.7 or higher
- macOS (for desktop notifications) or Linux/Windows (console and email notifications will work)
- Internet connection

## Installation

1. **Clone or download this repository**

2. **Create a virtual environment** (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

1. Copy the example configuration file:
   ```bash
   cp config.json.example config.json
   ```

2. Edit `config.json` to customize the monitor settings:

```json
{
  "check_interval": 300,
  "exam_url": "https://irsafam.org/ielts/timetable?model%5B%5D=cdielts",
  "location": "",
  "exam_type": "CDIELTS",
  "notification": {
    "email": {
      "enabled": true,
      "smtp_server": "smtp.gmail.com",
      "smtp_port": 587,
      "email": "your-email@gmail.com",
      "password": "your-app-password",
      "to_email": "recipient@example.com"
    },
    "desktop": {
      "enabled": true
    },
    "console": {
      "enabled": true
    }
  },
  "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
}
```

### Configuration Options

- **`check_interval`**: Time in seconds between checks (default: 300 = 5 minutes)
- **`exam_url`**: The URL of the IELTS timetable page to monitor
- **`location`**: Optional location filter (currently not used in parsing)
- **`exam_type`**: Optional exam type identifier
- **`notification.email`**: Email notification settings
  - **`enabled`**: Set to `true` to enable email notifications
  - **`smtp_server`**: SMTP server address (Gmail: `smtp.gmail.com`)
  - **`smtp_port`**: SMTP port (Gmail: `587`)
  - **`email`**: Your email address
  - **`password`**: Your email password or app-specific password (for Gmail, use an [App Password](https://support.google.com/accounts/answer/185833))
  - **`to_email`**: Recipient email address
- **`notification.desktop.enabled`**: Enable/disable macOS desktop notifications
- **`notification.console.enabled`**: Enable/disable console output

### Gmail Setup

If using Gmail for email notifications, you'll need to:
1. Enable 2-Factor Authentication on your Google account
2. Generate an [App Password](https://support.google.com/accounts/answer/185833)
3. Use the app password in the `password` field (not your regular Gmail password)

## Usage

### Quick Start

Use the provided shell script:
```bash
chmod +x run.sh
./run.sh
```

### Manual Start

1. **Activate the virtual environment** (if using one):
   ```bash
   source venv/bin/activate
   ```

2. **Run the monitor**:
   ```bash
   python ielts_monitor.py
   ```

3. **Stop the monitor**: Press `Ctrl+C`

The monitor will:
- Check for available slots at the configured interval
- Log all activity to `ielts_monitor.log`
- Send notifications when new slots are found
- Continue running until stopped

## How It Works

1. The monitor sends HTTP requests to the configured exam timetable URL
2. It parses the HTML response to extract exam slot information
3. It identifies available slots (those not marked as "disabled")
4. For each new available slot, it sends notifications via the enabled methods
5. It tracks seen slots to prevent duplicate notifications
6. The process repeats at the configured interval

## Logs

All monitoring activity is logged to `ielts_monitor.log` in the project directory. The log includes:
- Timestamp of each check
- Number of slots found
- Details of available and disabled slots
- Notification status
- Any errors encountered

## Troubleshooting

### No notifications received
- Check that notifications are enabled in `config.json`
- Verify the `exam_url` is correct and accessible
- Check `ielts_monitor.log` for errors

### Email notifications not working
- Verify SMTP settings are correct
- For Gmail, ensure you're using an App Password, not your regular password
- Check that 2FA is enabled on your Google account
- Review the log file for SMTP error messages

### Desktop notifications not appearing (macOS)
- Ensure "Do Not Disturb" is not enabled
- Check System Preferences > Notifications for Python/terminal app permissions

### Script stops unexpectedly
- Check `ielts_monitor.log` for error details
- Verify your internet connection
- Ensure the exam URL is still valid

## Notes

- The monitor is designed specifically for the irsafam.org IELTS timetable page structure
- Slots marked as "disabled" (full capacity) are logged but not notified
- The monitor runs indefinitely until manually stopped
- Network errors are handled gracefully; the monitor will retry after a short delay

## License

This project is provided as-is for personal use.

## Disclaimer

This tool is for monitoring purposes only. Always verify exam availability directly on the official website before booking. The authors are not responsible for any missed exam opportunities or booking issues.

