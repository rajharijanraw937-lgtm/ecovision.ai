"""SMS channel. Provider is chosen by environment variables (credentials never hardcoded):
- Twilio:   TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM   (international; trial accounts only send to verified numbers)
- Fast2SMS: FAST2SMS_API_KEY                                     (India; DLT/route rules of the account apply)
Indian numbers are normalised to E.164 (+91XXXXXXXXXX)."""
import os
import re
import requests


def provider():
    if os.environ.get('TWILIO_ACCOUNT_SID') and os.environ.get('TWILIO_AUTH_TOKEN') and os.environ.get('TWILIO_FROM'):
        return 'twilio'
    if os.environ.get('FAST2SMS_API_KEY'):
        return 'fast2sms'
    return None


def normalise(phone, default_cc='91'):
    digits = re.sub(r'\D', '', phone or '')
    if len(digits) == 10:
        digits = default_cc + digits
    elif len(digits) == 11 and digits.startswith('0'):
        digits = default_cc + digits[1:]
    return f'+{digits}' if 11 <= len(digits) <= 15 else None


def _text(title, body):
    text = f'EcoVision AI: {title}' + (f' - {body}' if body else '')
    return text[:300]


def send_sms(phone, title, body=None):
    number = normalise(phone)
    if not number:
        raise ValueError(f'Invalid phone number: {phone!r}')
    kind = provider()
    if kind == 'twilio':
        sid = os.environ['TWILIO_ACCOUNT_SID']
        r = requests.post(f'https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json', timeout=15,
                          auth=(sid, os.environ['TWILIO_AUTH_TOKEN']),
                          data={'From': os.environ['TWILIO_FROM'], 'To': number, 'Body': _text(title, body)})
    elif kind == 'fast2sms':
        r = requests.post('https://www.fast2sms.com/dev/bulkV2', timeout=15, headers={'authorization': os.environ['FAST2SMS_API_KEY']},
                          json={'route': os.environ.get('FAST2SMS_ROUTE', 'q'), 'message': _text(title, body), 'numbers': number[-10:]})
    else:
        raise RuntimeError('No SMS provider configured')
    if r.status_code >= 300:
        raise RuntimeError(f'{kind} error {r.status_code}: {r.text[:200]}')
    return 'ok'
