#!/usr/bin/env python3
"""
send_sms.py

Send a text message (SMS) using one of three methods:
  1) Twilio API (recommended for simplicity & reliability)
  2) AWS SNS (useful if you already use AWS)
  3) Carrier email-to-SMS gateway (cheap but unreliable & carrier-dependent)

Usage examples (recommended: Twilio):
  # Using environment variables (recommended)
  export SMS_PROVIDER="twilio"
  export TWILIO_ACCOUNT_SID="ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
  export TWILIO_AUTH_TOKEN="your_auth_token"
  export FROM_PHONE="+1234567890"   # Twilio phone number
  export TO_PHONE="+919876543210"
  python send_sms.py --body "Hello from Python!"

  # AWS SNS (requires boto3 and AWS credentials configured)
  export SMS_PROVIDER="sns"
  export FROM_PHONE=""   # not used for SNS, leave empty or omit
  export AWS_REGION="ap-south-1"
  python send_sms.py --to "+919876543210" --body "Hello via SNS!" --provider sns

  # Email-to-SMS (carrier gateway)
  export SMS_PROVIDER="gateway"
  export GATEWAY_DOMAIN="txtlocal.net"  # example (carrier-specific)
  export SMTP_HOST="smtp.gmail.com"
  export SMTP_PORT="587"
  export SMTP_USER="your@gmail.com"
  export SMTP_PASS="app_password"
  export FROM_EMAIL="your@gmail.com"
  python send_sms.py --to "919876543210" --body "SMS via email gateway" --provider gateway --gateway-domain "txtlocal.net"

Notes:
 - Twilio: create an account, buy/verify a number, use Account SID and Auth Token.
 - AWS SNS: configure AWS credentials (~/.aws/credentials or env vars) and permissions.
 - Email-to-SMS: each country/carrier has a different gateway domain and message size limits.

This script will not send anything unless you configure provider credentials and network access.
"""

import argparse
import os
import smtplib
import ssl
from email.message import EmailMessage
from typing import Optional

def send_via_twilio(account_sid: str, auth_token: str, from_phone: str, to_phone: str, body: str) -> None:
    try:
        from twilio.rest import Client
    except ImportError:
        raise SystemExit("twilio library not installed. Install with: pip install twilio")

    client = Client(account_sid, auth_token)
    message = client.messages.create(body=body, from_=from_phone, to=to_phone)
    print(f"Twilio: sent message SID={message.sid} status={message.status}")

def send_via_sns(region: str, to_phone: str, body: str) -> None:
    try:
        import boto3
        from botocore.exceptions import BotoCoreError, ClientError
    except ImportError:
        raise SystemExit("boto3 library not installed. Install with: pip install boto3")

    sns = boto3.client("sns", region_name=region)
    try:
        resp = sns.publish(PhoneNumber=to_phone, Message=body)
        print(f"SNS: MessageId={resp.get('MessageId')}")
    except (BotoCoreError, ClientError) as e:
        raise SystemExit(f"SNS send failed: {e}")

def send_via_gateway(smtp_host: str, smtp_port: int, smtp_user: Optional[str], smtp_pass: Optional[str],
                     from_email: str, to_number: str, gateway_domain: str, body: str) -> None:
    # Construct target email like: 919876543210@txtlocal.net or 19876543210@vtext.com (US)
    target_email = f"{to_number}@{gateway_domain}"
    msg = EmailMessage()
    msg["From"] = from_email
    msg["To"] = target_email
    msg["Subject"] = ""  # SMS gateways usually ignore subject
    msg.set_content(body)

    # Choose SSL vs STARTTLS by port heuristic
    use_ssl = int(smtp_port) == 465
    if use_ssl:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(smtp_host, smtp_port, context=context) as server:
            if smtp_user and smtp_pass:
                server.login(smtp_user, smtp_pass)
            server.send_message(msg)
    else:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
            server.ehlo()
            try:
                server.starttls(context=ssl.create_default_context())
                server.ehlo()
            except smtplib.SMTPException:
                pass
            if smtp_user and smtp_pass:
                server.login(smtp_user, smtp_pass)
            server.send_message(msg)
    print("Gateway: email-to-sms sent (gateway delivery depends on carrier).")

def parse_args():
    p = argparse.ArgumentParser(description="Send an SMS using Twilio, AWS SNS, or an email-to-SMS gateway.")
    p.add_argument("--provider", choices=["twilio", "sns", "gateway"], default=os.getenv("SMS_PROVIDER", "twilio"))
    p.add_argument("--to", help="Destination phone number in E.164 format (e.g. +919876543210). For gateway provider, you can pass local number without +.", default=os.getenv("TO_PHONE", None))
    p.add_argument("--from", dest="from_phone", help="From phone (for Twilio).", default=os.getenv("FROM_PHONE", None))
    p.add_argument("--body", required=True, help="SMS body text (plain).")
    p.add_argument("--twilio-sid", default=os.getenv("TWILIO_ACCOUNT_SID", None))
    p.add_argument("--twilio-token", default=os.getenv("TWILIO_AUTH_TOKEN", None))
    p.add_argument("--aws-region", default=os.getenv("AWS_REGION", "us-east-1"))
    p.add_argument("--smtp-host", default=os.getenv("SMTP_HOST", None))
    p.add_argument("--smtp-port", type=int, default=int(os.getenv("SMTP_PORT", "587")))
    p.add_argument("--smtp-user", default=os.getenv("SMTP_USER", None))
    p.add_argument("--smtp-pass", default=os.getenv("SMTP_PASS", None))
    p.add_argument("--from-email", default=os.getenv("FROM_EMAIL", None))
    p.add_argument("--gateway-domain", default=os.getenv("GATEWAY_DOMAIN", None), help="Carrier gateway domain for email-to-SMS (e.g., vtext.com)")
    return p.parse_args()

def main():
    args = parse_args()

    provider = args.provider
    body = args.body

    if provider == "twilio":
        sid = args.twilio_sid
        token = args.twilio_token
        from_phone = args.from_phone
        to_phone = args.to or os.getenv("TO_PHONE")
        if not all([sid, token, from_phone, to_phone]):
            raise SystemExit("Twilio requires TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, FROM_PHONE and TO_PHONE.")
        send_via_twilio(sid, token, from_phone, to_phone, body)

    elif provider == "sns":
        region = args.aws_region
        to_phone = args.to or os.getenv("TO_PHONE")
        if not to_phone:
            raise SystemExit("SNS requires a destination phone number (E.164).")
        send_via_sns(region, to_phone, body)

    elif provider == "gateway":
        smtp_host = args.smtp_host
        smtp_port = args.smtp_port
        smtp_user = args.smtp_user
        smtp_pass = args.smtp_pass
        from_email = args.from_email
        gateway_domain = args.gateway_domain
        to_number = args.to or os.getenv("TO_NUMBER")
        if not all([smtp_host, from_email, gateway_domain, and to_number]):
            raise SystemExit("Gateway method requires SMTP_HOST, FROM_EMAIL, GATEWAY_DOMAIN, and the recipient number.")
        # For gateway, ensure number is carrier-local format expected by gateway (often without + and country code may be required)
        send_via_gateway(smtp_host, smtp_port, smtp_user, smtp_pass, from_email, to_number, gateway_domain, body)
    else:
        raise SystemExit("Unknown provider. Choose from twilio, sns, gateway.")

if __name__ == "__main__":
    main()
