from django.core.mail import send_mail
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

def send_otp_email(email, otp):
    """Send OTP email to user with enhanced error handling and debugging"""
    subject = 'Verify Your Account - OTP'
    message = f'''Hello,

Your OTP for account verification is: {otp}

Please use this OTP to verify your account. This OTP is valid for 5 minutes.

If you didn't request this, please ignore this email.

Best regards,
E-commerce Team'''
    
    try:
        # Log email attempt
        logger.info(f"Attempting to send OTP email to: {email}")
        logger.info(f"From email: {settings.EMAIL_HOST_USER}")
        
        # Send email
        result = send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )
        
        if result == 1:
            logger.info(f"✅ OTP email sent successfully to {email}")
            return True
        else:
            logger.error(f"❌ Failed to send OTP email to {email}: send_mail returned {result}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Exception while sending OTP email to {email}: {str(e)}")
        logger.error(f"Email settings - Host: {settings.EMAIL_HOST}, User: {settings.EMAIL_HOST_USER}")
        return False


def send_password_reset_email(email, otp):
    """Send password reset OTP email to user"""
    subject = 'Password Reset Request - OTP'
    message = f'''Hello,

Your OTP for password reset is: {otp}

Please use this OTP to reset your password. This OTP is valid for 5 minutes.

If you didn't request a password reset, please ignore this email.

Best regards,
E-commerce Team'''
    
    try:
        # Log email attempt
        logger.info(f"Attempting to send password reset OTP email to: {email}")
        
        # Send email
        result = send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )
        
        if result == 1:
            logger.info(f"✅ Password reset OTP email sent successfully to {email}")
            return True
        else:
            logger.error(f"❌ Failed to send password reset OTP email to {email}: send_mail returned {result}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Exception while sending password reset OTP email to {email}: {str(e)}")
        return False
