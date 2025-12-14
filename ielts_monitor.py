#!/usr/bin/env python3
"""
IELTS Exam Availability Monitor
Continuously checks for available exam slots and notifies when found.
"""

import time
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import json
import os
from typing import List, Dict
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ielts_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class IELTSMonitor:
    """Monitors IELTS exam availability and sends notifications."""
    
    def __init__(self, config_path: str = "config.json"):
        """Initialize the monitor with configuration."""
        self.config = self.load_config(config_path)
        self.seen_slots = set()
        self.session = requests.Session()
        self.setup_session()
        
    def load_config(self, config_path: str) -> Dict:
        """Load configuration from JSON file."""
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return json.load(f)
        else:
            return {
                "check_interval": 300,
                "exam_url": "",
                "location": "",
                "exam_type": "",
                "notification": {
                    "email": {
                        "enabled": False,
                        "smtp_server": "smtp.gmail.com",
                        "smtp_port": 587,
                        "email": "",
                        "password": "",
                        "to_email": ""
                    },
                    "desktop": {
                        "enabled": True
                    },
                    "console": {
                        "enabled": True
                    }
                },
                "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            }
    
    def setup_session(self):
        """Setup HTTP session with headers."""
        self.session.headers.update({
            'User-Agent': self.config.get('user_agent', 'Mozilla/5.0'),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
    
    def check_availability(self) -> List[Dict]:
        """
        Check for available exam slots on irsafam.org.
        Customized for https://irsafam.org/ielts/timetable
        """
        exam_url = self.config.get('exam_url')
        if not exam_url:
            logger.warning("No exam URL configured. Please set 'exam_url' in config.json")
            return []
        
        try:
            logger.info(f"Checking availability at {exam_url}")
            response = self.session.get(exam_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            available_slots = []
            all_slots = soup.find_all('a', class_=lambda x: x and 'exam__item' in x)
            
            logger.info(f"Found {len(all_slots)} total exam slots")
            
            disabled_slots = []
            
            for slot in all_slots:
                classes = slot.get('class', [])
                if 'disabled' in classes:
                    date_elem = slot.find('time')
                    date_str = 'N/A'
                    if date_elem:
                        date_inner = date_elem.find('date')
                        if date_inner:
                            spans = date_inner.find_all('span')
                            if len(spans) >= 2:
                                day_month = spans[0].get_text().strip()
                                year = spans[1].get_text().strip()
                                date_str = f"{day_month} {year}"
                    
                    time_elem = slot.find('em')
                    time_str = time_elem.get_text().strip() if time_elem else 'N/A'
                    
                    location_elem = slot.find('h5')
                    location = location_elem.get_text().strip() if location_elem else 'N/A'
                    
                    disabled_slots.append({
                        'date': date_str,
                        'time': time_str,
                        'location': location
                    })
                    continue
                
                date_elem = slot.find('time')
                date_str = 'N/A'
                if date_elem:
                    date_inner = date_elem.find('date')
                    if date_inner:
                        spans = date_inner.find_all('span')
                        if len(spans) >= 2:
                            day_month = spans[0].get_text().strip()
                            year = spans[1].get_text().strip()
                            date_str = f"{day_month} {year}"
                
                time_elem = slot.find('em')
                time_str = time_elem.get_text().strip() if time_elem else 'N/A'
                
                location_elem = slot.find('h5')
                location = location_elem.get_text().strip() if location_elem else 'N/A'
                
                exam_type_elem = slot.find('span', class_='exam_type')
                exam_type = exam_type_elem.get_text().strip() if exam_type_elem else 'N/A'
                
                farsi_date_elem = slot.find('span', class_='farsi_date')
                farsi_date = farsi_date_elem.get_text().strip() if farsi_date_elem else 'N/A'
                
                booking_url = slot.get('href', '')
                if booking_url:
                    if booking_url.startswith('/'):
                        from urllib.parse import urljoin
                        booking_url = urljoin(exam_url, booking_url)
                else:
                    booking_url = exam_url
                    logger.info(f"No direct registration link found for slot. Using timetable page: {exam_url}")
                
                slot_info = {
                    'date': date_str,
                    'farsi_date': farsi_date,
                    'time': time_str,
                    'location': location,
                    'exam_type': exam_type,
                    'url': booking_url,
                    'timestamp': datetime.now().isoformat()
                }
                available_slots.append(slot_info)
            
            if disabled_slots:
                logger.info(f"Found {len(disabled_slots)} slots with full capacity (disabled):")
                for ds in disabled_slots:
                    logger.info(f"  - {ds['date']} | {ds['time']} | {ds['location']}")
            
            if available_slots:
                logger.info(f"Found {len(available_slots)} available slots!")
            else:
                logger.info("No available slots found at this time.")
            
            return available_slots
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error checking availability: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return []
    
    def is_new_slot(self, slot: Dict) -> bool:
        """Check if this is a new slot we haven't seen before."""
        slot_id = f"{slot.get('date', '')}_{slot.get('time', '')}_{slot.get('location', '')}"
        if slot_id not in self.seen_slots:
            self.seen_slots.add(slot_id)
            return True
        return False
    
    def send_notification(self, slot: Dict):
        """Send notification about available slot."""
        booking_url = slot.get('url', self.config.get('exam_url', ''))
        
        message = f"IELTS Exam Slot Available!\n\n"
        message += f"Date: {slot.get('date', 'N/A')}\n"
        message += f"Persian Date: {slot.get('farsi_date', 'N/A')}\n"
        message += f"Time: {slot.get('time', 'N/A')}\n"
        message += f"Location: {slot.get('location', 'N/A')}\n"
        message += f"Exam Type: {slot.get('exam_type', 'N/A')}\n"
        message += f"\nRegistration Link:\n{booking_url}\n"
        message += f"\nACT QUICKLY! Slots fill up fast. Click the link above to register now!"
        
        if self.config.get('notification', {}).get('console', {}).get('enabled', True):
            print("\n" + "="*60)
            print(message)
            print("="*60 + "\n")
        
        if self.config.get('notification', {}).get('desktop', {}).get('enabled', True):
            self.send_desktop_notification("IELTS Slot Available!", message)
        
        email_config = self.config.get('notification', {}).get('email', {})
        if email_config.get('enabled', False):
            self.send_email_notification(message, booking_url, email_config)
    
    def send_desktop_notification(self, title: str, message: str):
        """Send desktop notification."""
        try:
            import subprocess
            subprocess.run([
                'osascript',
                '-e', f'display notification "{message}" with title "{title}" sound name "Glass"'
            ], check=False)
        except Exception as e:
            logger.warning(f"Could not send desktop notification: {e}")
    
    def send_email_notification(self, message: str, booking_url: str, email_config: Dict):
        """Send email notification."""
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart()
            msg['From'] = email_config.get('email')
            msg['To'] = email_config.get('to_email')
            msg['Subject'] = "IELTS Exam Slot Available - Register Now!"
            
            html_message = f"""
            <html>
            <body style="font-family: Arial, sans-serif; direction: ltr;">
                <h2 style="color: #28a745;">IELTS Exam Slot Available!</h2>
                <div style="background-color: #f8f9fa; padding: 20px; border-radius: 5px; margin: 20px 0;">
                    <pre style="font-family: Arial, sans-serif; white-space: pre-wrap;">{message}</pre>
                </div>
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{booking_url}" style="background-color: #28a745; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; font-weight: bold; display: inline-block;">Register Now</a>
                </div>
                <p style="color: #dc3545; font-weight: bold;">ACT QUICKLY! Slots fill up fast. Click the button above to register immediately.</p>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(message, 'plain', 'utf-8'))
            msg.attach(MIMEText(html_message, 'html', 'utf-8'))
            
            server = smtplib.SMTP(email_config.get('smtp_server'), email_config.get('smtp_port'))
            server.starttls()
            server.login(email_config.get('email'), email_config.get('password'))
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email notification sent successfully to {email_config.get('to_email')}")
        except Exception as e:
            logger.error(f"Failed to send email notification: {e}")
            import traceback
            logger.error(traceback.format_exc())
    
    def run(self):
        """Main monitoring loop."""
        logger.info("Starting IELTS availability monitor...")
        logger.info(f"Check interval: {self.config.get('check_interval', 300)} seconds")
        
        while True:
            try:
                available_slots = self.check_availability()
                
                for slot in available_slots:
                    if self.is_new_slot(slot):
                        logger.info(f"New slot found: {slot}")
                        self.send_notification(slot)
                
                if not available_slots:
                    logger.info("No available slots found. Continuing to monitor...")
                
                time.sleep(self.config.get('check_interval', 300))
                
            except KeyboardInterrupt:
                logger.info("Monitoring stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(60)


def main():
    """Main entry point."""
    monitor = IELTSMonitor()
    monitor.run()


if __name__ == "__main__":
    main()