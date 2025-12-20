"""
Multi-Channel Notification Service
Support: Email, SMS, Zalo, Push Notifications
"""
import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, Dict, Any, List
import os
from datetime import datetime


class NotificationConfig:
    """Notification Service Configuration"""
    
    # Email Configuration (SMTP)
    EMAIL_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
    EMAIL_PORT = int(os.getenv("SMTP_PORT", "587"))
    EMAIL_USERNAME = os.getenv("SMTP_USERNAME", "")
    EMAIL_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    EMAIL_FROM = os.getenv("EMAIL_FROM", "noreply@medipass.ai")
    
    # SMS Configuration (Twilio/VNPT SMS)
    SMS_API_KEY = os.getenv("SMS_API_KEY", "")
    SMS_API_URL = os.getenv("SMS_API_URL", "https://api.sms.vnpt.vn/send")
    SMS_BRAND_NAME = os.getenv("SMS_BRAND_NAME", "MediPass")
    
    # Zalo Configuration (Zalo OA)
    ZALO_ACCESS_TOKEN = os.getenv("ZALO_ACCESS_TOKEN", "")
    ZALO_OA_ID = os.getenv("ZALO_OA_ID", "")
    ZALO_API_URL = "https://openapi.zalo.me/v2.0/oa/message"
    
    # Push Notification (Firebase)
    FIREBASE_SERVER_KEY = os.getenv("FIREBASE_SERVER_KEY", "")
    FIREBASE_API_URL = "https://fcm.googleapis.com/fcm/send"


class EmailService:
    """Email Notification Service"""
    
    def __init__(self):
        self.config = NotificationConfig()
    
    async def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        html: bool = True
    ) -> Dict[str, Any]:
        """
        Send email notification
        
        Args:
            to_email: Recipient email
            subject: Email subject
            body: Email content
            html: Send as HTML (default True)
            
        Returns:
            Dict with send status
        """
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.config.EMAIL_FROM
            msg['To'] = to_email
            
            # Add body
            if html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            with smtplib.SMTP(self.config.EMAIL_HOST, self.config.EMAIL_PORT) as server:
                server.starttls()
                server.login(self.config.EMAIL_USERNAME, self.config.EMAIL_PASSWORD)
                server.send_message(msg)
            
            return {
                "success": True,
                "channel": "email",
                "to": to_email,
                "message": "Email sent successfully"
            }
            
        except Exception as e:
            return {
                "success": False,
                "channel": "email",
                "error": str(e)
            }
    
    async def send_appointment_reminder(
        self,
        to_email: str,
        patient_name: str,
        doctor_name: str,
        appointment_date: str,
        appointment_time: str
    ) -> Dict[str, Any]:
        """Send appointment reminder email"""
        
        subject = "🏥 MediPass - Appointment Reminder"
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center;">
                    <h1 style="color: white; margin: 0;">🏥 MediPass AI</h1>
                </div>
                
                <div style="padding: 30px; background-color: #f9f9f9;">
                    <h2 style="color: #333;">Appointment Reminder</h2>
                    
                    <p>Dear <strong>{patient_name}</strong>,</p>
                    
                    <p>This is a reminder about your upcoming appointment:</p>
                    
                    <div style="background-color: white; padding: 20px; border-radius: 10px; margin: 20px 0;">
                        <p><strong>👨‍⚕️ Doctor:</strong> Dr. {doctor_name}</p>
                        <p><strong>📅 Date:</strong> {appointment_date}</p>
                        <p><strong>⏰ Time:</strong> {appointment_time}</p>
                    </div>
                    
                    <p><strong>Please arrive 15 minutes early.</strong></p>
                    
                    <p>If you need to reschedule, please contact us at least 24 hours in advance.</p>
                    
                    <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd;">
                        <p style="color: #666; font-size: 12px;">
                            This is an automated message from MediPass AI Healthcare System.<br>
                            Please do not reply to this email.
                        </p>
                    </div>
                </div>
            </body>
        </html>
        """
        
        return await self.send_email(to_email, subject, html_body, html=True)
    
    async def send_test_results_notification(
        self,
        to_email: str,
        patient_name: str,
        test_name: str,
        result_url: str = None
    ) -> Dict[str, Any]:
        """Send test results notification"""
        
        subject = "📋 MediPass - Lab Test Results Available"
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center;">
                    <h1 style="color: white; margin: 0;">🏥 MediPass AI</h1>
                </div>
                
                <div style="padding: 30px; background-color: #f9f9f9;">
                    <h2 style="color: #333;">Lab Test Results Ready</h2>
                    
                    <p>Dear <strong>{patient_name}</strong>,</p>
                    
                    <p>Your lab test results are now available:</p>
                    
                    <div style="background-color: white; padding: 20px; border-radius: 10px; margin: 20px 0;">
                        <p><strong>📋 Test:</strong> {test_name}</p>
                        <p><strong>✅ Status:</strong> Completed</p>
                    </div>
                    
                    {f'<p><a href="{result_url}" style="display: inline-block; background-color: #667eea; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; margin-top: 10px;">View Results</a></p>' if result_url else ''}
                    
                    <p>You can also view your results by logging into your MediPass account.</p>
                    
                    <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd;">
                        <p style="color: #666; font-size: 12px;">
                            This is an automated message from MediPass AI Healthcare System.
                        </p>
                    </div>
                </div>
            </body>
        </html>
        """
        
        return await self.send_email(to_email, subject, html_body, html=True)


class SMSService:
    """SMS Notification Service"""
    
    def __init__(self):
        self.config = NotificationConfig()
    
    async def send_sms(
        self,
        phone_number: str,
        message: str
    ) -> Dict[str, Any]:
        """
        Send SMS notification
        
        Args:
            phone_number: Recipient phone number (format: +84xxxxxxxxx)
            message: SMS content
            
        Returns:
            Dict with send status
        """
        try:
            # Format phone number
            if not phone_number.startswith('+'):
                phone_number = '+84' + phone_number.lstrip('0')
            
            # Send SMS via API
            response = requests.post(
                self.config.SMS_API_URL,
                json={
                    "api_key": self.config.SMS_API_KEY,
                    "brand_name": self.config.SMS_BRAND_NAME,
                    "phone": phone_number,
                    "message": message
                },
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "channel": "sms",
                    "to": phone_number,
                    "message": "SMS sent successfully"
                }
            else:
                return {
                    "success": False,
                    "channel": "sms",
                    "error": f"SMS API error: {response.status_code}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "channel": "sms",
                "error": str(e)
            }
    
    async def send_appointment_sms(
        self,
        phone_number: str,
        patient_name: str,
        doctor_name: str,
        appointment_date: str,
        appointment_time: str
    ) -> Dict[str, Any]:
        """Send appointment reminder SMS"""
        
        message = f"""
[MediPass] Nhac nho hen kham:
- Benh nhan: {patient_name}
- Bac si: Dr. {doctor_name}
- Ngay: {appointment_date}
- Gio: {appointment_time}
Den som 15 phut. Hotline: 1900-xxxx
        """.strip()
        
        return await self.send_sms(phone_number, message)
    
    async def send_otp_sms(
        self,
        phone_number: str,
        otp_code: str
    ) -> Dict[str, Any]:
        """Send OTP verification SMS"""
        
        message = f"""
[MediPass] Ma xac thuc OTP cua ban la: {otp_code}
Ma co hieu luc trong 5 phut.
KHONG chia se ma nay cho bat ky ai.
        """.strip()
        
        return await self.send_sms(phone_number, message)


class ZaloService:
    """Zalo OA Notification Service"""
    
    def __init__(self):
        self.config = NotificationConfig()
    
    async def send_zalo_message(
        self,
        user_id: str,
        message: str,
        template_id: str = None
    ) -> Dict[str, Any]:
        """
        Send Zalo OA message
        
        Args:
            user_id: Zalo user ID
            message: Message content
            template_id: Zalo template ID (if using template)
            
        Returns:
            Dict with send status
        """
        try:
            headers = {
                "Content-Type": "application/json",
                "access_token": self.config.ZALO_ACCESS_TOKEN
            }
            
            payload = {
                "recipient": {
                    "user_id": user_id
                },
                "message": {
                    "text": message
                }
            }
            
            response = requests.post(
                self.config.ZALO_API_URL,
                headers=headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "channel": "zalo",
                    "to": user_id,
                    "message": "Zalo message sent successfully"
                }
            else:
                return {
                    "success": False,
                    "channel": "zalo",
                    "error": f"Zalo API error: {response.status_code}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "channel": "zalo",
                "error": str(e)
            }
    
    async def send_appointment_zalo(
        self,
        user_id: str,
        patient_name: str,
        doctor_name: str,
        appointment_date: str,
        appointment_time: str
    ) -> Dict[str, Any]:
        """Send appointment reminder via Zalo"""
        
        message = f"""
🏥 MEDIPASS - NHẮC NHỞ HẸN KHÁM

👤 Bệnh nhân: {patient_name}
👨‍⚕️ Bác sĩ: Dr. {doctor_name}
📅 Ngày khám: {appointment_date}
⏰ Giờ khám: {appointment_time}

📍 Vui lòng đến sớm 15 phút
☎️ Hotline: 1900-xxxx

Cảm ơn bạn đã tin tưởng MediPass!
        """.strip()
        
        return await self.send_zalo_message(user_id, message)


class PushNotificationService:
    """Push Notification Service (Firebase Cloud Messaging)"""
    
    def __init__(self):
        self.config = NotificationConfig()
    
    async def send_push_notification(
        self,
        device_token: str,
        title: str,
        body: str,
        data: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Send push notification
        
        Args:
            device_token: FCM device token
            title: Notification title
            body: Notification body
            data: Additional data
            
        Returns:
            Dict with send status
        """
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"key={self.config.FIREBASE_SERVER_KEY}"
            }
            
            payload = {
                "to": device_token,
                "notification": {
                    "title": title,
                    "body": body,
                    "sound": "default",
                    "badge": "1"
                },
                "data": data or {}
            }
            
            response = requests.post(
                self.config.FIREBASE_API_URL,
                headers=headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "channel": "push",
                    "message": "Push notification sent successfully"
                }
            else:
                return {
                    "success": False,
                    "channel": "push",
                    "error": f"FCM error: {response.status_code}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "channel": "push",
                "error": str(e)
            }


class MultiChannelNotificationService:
    """
    Multi-Channel Notification Service
    Orchestrates Email, SMS, Zalo, and Push notifications
    """
    
    def __init__(self):
        self.email = EmailService()
        self.sms = SMSService()
        self.zalo = ZaloService()
        self.push = PushNotificationService()
    
    async def send_notification(
        self,
        channels: List[str],
        recipient: Dict[str, str],
        notification_type: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Send notification via multiple channels
        
        Args:
            channels: List of channels ['email', 'sms', 'zalo', 'push']
            recipient: Dict with contact info {email, phone, zalo_id, device_token}
            notification_type: Type of notification
            data: Notification data
            
        Returns:
            Dict with results for each channel
        """
        results = {}
        
        # Email
        if 'email' in channels and recipient.get('email'):
            if notification_type == 'appointment_reminder':
                results['email'] = await self.email.send_appointment_reminder(
                    to_email=recipient['email'],
                    patient_name=data.get('patient_name'),
                    doctor_name=data.get('doctor_name'),
                    appointment_date=data.get('appointment_date'),
                    appointment_time=data.get('appointment_time')
                )
            elif notification_type == 'test_results':
                results['email'] = await self.email.send_test_results_notification(
                    to_email=recipient['email'],
                    patient_name=data.get('patient_name'),
                    test_name=data.get('test_name'),
                    result_url=data.get('result_url')
                )
        
        # SMS
        if 'sms' in channels and recipient.get('phone'):
            if notification_type == 'appointment_reminder':
                results['sms'] = await self.sms.send_appointment_sms(
                    phone_number=recipient['phone'],
                    patient_name=data.get('patient_name'),
                    doctor_name=data.get('doctor_name'),
                    appointment_date=data.get('appointment_date'),
                    appointment_time=data.get('appointment_time')
                )
            elif notification_type == 'otp':
                results['sms'] = await self.sms.send_otp_sms(
                    phone_number=recipient['phone'],
                    otp_code=data.get('otp_code')
                )
        
        # Zalo
        if 'zalo' in channels and recipient.get('zalo_id'):
            if notification_type == 'appointment_reminder':
                results['zalo'] = await self.zalo.send_appointment_zalo(
                    user_id=recipient['zalo_id'],
                    patient_name=data.get('patient_name'),
                    doctor_name=data.get('doctor_name'),
                    appointment_date=data.get('appointment_date'),
                    appointment_time=data.get('appointment_time')
                )
        
        # Push Notification
        if 'push' in channels and recipient.get('device_token'):
            results['push'] = await self.push.send_push_notification(
                device_token=recipient['device_token'],
                title=data.get('title', 'MediPass Notification'),
                body=data.get('body', ''),
                data=data
            )
        
        return {
            "success": any(r.get('success') for r in results.values()),
            "channels": results,
            "timestamp": datetime.now().isoformat()
        }


# Global instance
notification_service = MultiChannelNotificationService()
