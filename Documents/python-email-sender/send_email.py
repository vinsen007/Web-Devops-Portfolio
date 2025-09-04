#!/usr/bin/env python3
"""
send_email.py
A robust, single-file Python script to send an email via SMTP (supports HTML body and attachments).

Usage examples:
  # 1) Set environment variables (recommended) and run:
  #    On macOS/Linux:
  #      export SMTP_HOST="smtp.gmail.com"
  #      export SMTP_PORT="587"
  #      export SMTP_USER="your@gmail.com"
  #      export SMTP_PASS="your_app_password_or_smtp_password"
  #      export FROM_EMAIL="your@gmail.com"
  #      python3 send_email.py --to "friend@example.com" --subject "Hello" --text "This is a test"
  #
  #    On Windows (PowerShell):
  #      setx SMTP_HOST "smtp.gmail.com"
  #      setx SMTP_PORT "587"
  #      setx SMTP_USER "your@gmail.com"
  #      setx SMTP_PASS "your_app_password_or_smtp_password"
  #      setx FROM_EMAIL "your@gmail.com"
  #      # Reopen shell, then:
  #      python send_email.py --to "friend@example.com" --subject "Hello" --text "This is a test"
  #
  # 2) Pass SMTP options directly as flags:
  #      python3 send_email.py --smtp-host smtp.gmail.com --smtp-port 587 --smtp-user your@gmail.com --smtp-pass APP_OR_SMTP_PASSWORD \
  #                            --from your@gmail.com --to friend@example.com --subject "Hi" --text "Body" --html "<b>Body</b>" \
  #                            --attach "/path/to/file.pdf" --attach "image.png"
  #
  # Notes for Gmail:
  #  - If you use a regular Gmail account, enable 2FA and create an App Password, then use that as SMTP_PASS.
  #  - SMTP settings: host=smtp.gmail.com, port=587 (STARTTLS) or 465 (SSL).
  #
  # Notes for Outlook/Office365:
  #  - host=smtp.office365.com, port=587 (STARTTLS).
  #
  # Notes for AWS SES (in your region):
  #  - host=email-smtp.<region>.amazonaws.com (e.g., email-smtp.ap-south-1.amazonaws.com), port=587.
  #  - Use your SES SMTP username/password from AWS console.
"""
import argparse
import os
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import make_msgid

def build_message(
    from_addr: str,
    to_addrs: list[str],
    subject: str,
    text_body: str | None = None,
    html_body: str | None = None,
    cc_addrs: list[str] | None = None,
    bcc_addrs: list[str] | None = None,
    attachments: list[str] | None = None,
) -> EmailMessage:
    msg = EmailMessage()
    msg["From"] = from_addr
    msg["To"] = ", ".join(to_addrs)
    if cc_addrs:
        msg["Cc"] = ", ".join(cc_addrs)
    msg["Subject"] = subject

    # Plaintext and/or HTML body
    if html_body and text_body:
        # Alternative (multipart/alternative)
        msg.set_content(text_body)
        msg.add_alternative(html_body, subtype="html")
    elif html_body:
        # Provide a simple text fallback
        msg.set_content("This email contains HTML content. Please use an HTML-capable client.")
        msg.add_alternative(html_body, subtype="html")
    else:
        msg.set_content(text_body or "")

    # Add a CID for inline images if needed (example placeholder)
    # cid = make_msgid(domain="example.com")

    # Attach files
    for path in attachments or []:
        path = path.strip('"').strip("'")
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Attachment not found: {path}")
        with open(path, "rb") as f:
            data = f.read()
        filename = os.path.basename(path)
        # Heuristic: guess maintype/subtype
        import mimetypes
        ctype, encoding = mimetypes.guess_type(filename)
        if ctype is None:
            maintype, subtype = "application", "octet-stream"
        else:
            maintype, subtype = ctype.split("/", 1)
        msg.add_attachment(data, maintype=maintype, subtype=subtype, filename=filename)

    # BCC is not added to headers; keep separately
    all_recipients = list(to_addrs)
    if cc_addrs:
        all_recipients.extend(cc_addrs)
    if bcc_addrs:
        all_recipients.extend(bcc_addrs)

    return msg, all_recipients

def send_email(
    smtp_host: str,
    smtp_port: int,
    smtp_user: str | None,
    smtp_pass: str | None,
    from_addr: str,
    to_addrs: list[str],
    subject: str,
    text_body: str | None = None,
    html_body: str | None = None,
    cc_addrs: list[str] | None = None,
    bcc_addrs: list[str] | None = None,
    attachments: list[str] | None = None,
    use_ssl: bool | None = None,
    timeout: float = 30.0,
):
    msg, rcpts = build_message(
        from_addr=from_addr,
        to_addrs=to_addrs,
        subject=subject,
        text_body=text_body,
        html_body=html_body,
        cc_addrs=cc_addrs,
        bcc_addrs=bcc_addrs,
        attachments=attachments,
    )

    # Auto-detect SSL if port==465 unless overridden
    if use_ssl is None:
        use_ssl = int(smtp_port) == 465

    if use_ssl:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(smtp_host, int(smtp_port), timeout=timeout, context=context) as server:
            if smtp_user and smtp_pass:
                server.login(smtp_user, smtp_pass)
            server.send_message(msg, from_addr=from_addr, to_addrs=rcpts)
    else:
        with smtplib.SMTP(smtp_host, int(smtp_port), timeout=timeout) as server:
            server.ehlo()
            try:
                server.starttls(context=ssl.create_default_context())
                server.ehlo()
            except smtplib.SMTPException:
                # Some servers may not support STARTTLS; continue without it (not recommended).
                pass
            if smtp_user and smtp_pass:
                server.login(smtp_user, smtp_pass)
            server.send_message(msg, from_addr=from_addr, to_addrs=rcpts)

def parse_args():
    p = argparse.ArgumentParser(description="Send an email via SMTP (supports HTML and attachments).")
    p.add_argument("--smtp-host", default=os.getenv("SMTP_HOST", ""))
    p.add_argument("--smtp-port", type=int, default=int(os.getenv("SMTP_PORT", "587")))
    p.add_argument("--smtp-user", default=os.getenv("SMTP_USER", ""))
    p.add_argument("--smtp-pass", default=os.getenv("SMTP_PASS", ""))
    p.add_argument("--from", dest="from_addr", default=os.getenv("FROM_EMAIL", ""))
    p.add_argument("--to", nargs="+", required=True, help="One or more recipient email addresses")
    p.add_argument("--cc", nargs="*", default=[], help="Optional CC addresses")
    p.add_argument("--bcc", nargs="*", default=[], help="Optional BCC addresses")
    p.add_argument("--subject", required=True)
    p.add_argument("--text", default=None, help="Plaintext body")
    p.add_argument("--html", default=None, help="HTML body (optional)")
    p.add_argument("--attach", nargs="*", default=[], help="Attachment file paths")
    p.add_argument("--ssl", action="store_true", help="Use SSL (typically port 465). If omitted, STARTTLS is attempted.")
    return p.parse_args()

def main():
    args = parse_args()

    # Basic validation
    missing = []
    if not args.smtp_host:
        missing.append("SMTP host")
    if not args.from_addr:
        missing.append("From address")
    if missing:
        raise SystemExit(f"Missing required config: {', '.join(missing)}. Use flags or environment variables.")

    send_email(
        smtp_host=args.smtp_host,
        smtp_port=args.smtp_port,
        smtp_user=args.smtp_user or None,
        smtp_pass=args.smtp_pass or None,
        from_addr=args.from_addr,
        to_addrs=args.to,
        subject=args.subject,
        text_body=args.text,
        html_body=args.html,
        cc_addrs=args.cc or None,
        bcc_addrs=args.bcc or None,
        attachments=args.attach or None,
        use_ssl=args.ssl or None,
    )
    print("Email sent (or queued) successfully.")

if __name__ == "__main__":
    main()
