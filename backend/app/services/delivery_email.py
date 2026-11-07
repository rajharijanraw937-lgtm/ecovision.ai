"""SMTP email channel. Configured only through environment variables (never hardcoded credentials)."""
import os
import smtplib
from email.message import EmailMessage
from email.utils import make_msgid, formatdate


def settings():
    host = os.environ.get('SMTP_HOST')
    if not host or (os.environ.get('SMTP_USER') and not os.environ.get('SMTP_PASSWORD')):
        return None  # half-configured (e.g. Gmail without its App Password) counts as not configured
    return {
        'host': host, 'port': int(os.environ.get('SMTP_PORT', 587)),
        'user': os.environ.get('SMTP_USER'), 'password': os.environ.get('SMTP_PASSWORD'),
        'sender': os.environ.get('SMTP_FROM', 'EcoVision AI <no-reply@ecovision.local>'),
        'tls': os.environ.get('SMTP_TLS', 'starttls').lower(),  # starttls | ssl | none
        'app_url': os.environ.get('APP_BASE_URL', '').rstrip('/'),
    }


def build_message(cfg, to_addr, title, body, link):
    msg = EmailMessage()
    msg['Subject'] = f'EcoVision AI: {title}'
    msg['From'] = cfg['sender']
    msg['To'] = to_addr
    msg['Message-ID'], msg['Date'] = make_msgid(domain='ecovision.ai'), formatdate(localtime=True)  # Gmail rejects mail without these
    url = f"{cfg['app_url']}{link}" if link and cfg['app_url'] else None
    text = f"{title}\n\n{body or ''}\n"
    if url:
        text += f"\nOpen in EcoVision AI: {url}\n"
    text += "\nYou receive this because email notifications are switched on in your EcoVision AI notification preferences."
    msg.set_content(text)
    return msg


def send_email(cfg, to_addr, title, body, link=None):
    msg = build_message(cfg, to_addr, title, body, link)
    if cfg['tls'] == 'ssl':
        server = smtplib.SMTP_SSL(cfg['host'], cfg['port'], timeout=15)
    else:
        server = smtplib.SMTP(cfg['host'], cfg['port'], timeout=15)
        if cfg['tls'] == 'starttls':
            server.starttls()
    try:
        if cfg['user']:
            server.login(cfg['user'], cfg['password'] or '')
        server.send_message(msg)
    finally:
        server.quit()
