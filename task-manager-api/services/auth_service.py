import base64
import hashlib
import hmac
import json
import os
import time


def _b64url(data):
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode('ascii')


def _b64url_decode(value):
    return base64.urlsafe_b64decode(value + '=' * (-len(value) % 4))


def create_access_token(user):
    secret = os.getenv('JWT_SECRET') or os.getenv('SECRET_KEY')
    if not secret:
        if os.getenv('FLASK_ENV') == 'production' or os.getenv('APP_ENV') == 'production':
            raise ValueError('JWT_SECRET is required in production')
        secret = 'development-only-change-me'

    lifetime = int(os.getenv('JWT_EXP_SECONDS', '3600'))
    header = {'alg': 'HS256', 'typ': 'JWT'}
    payload = {
        'sub': str(user.id),
        'role': user.role,
        'iat': int(time.time()),
        'exp': int(time.time()) + lifetime,
    }

    header_segment = _b64url(json.dumps(header, separators=(',', ':')).encode())
    payload_segment = _b64url(json.dumps(payload, separators=(',', ':')).encode())
    signing_input = f'{header_segment}.{payload_segment}'.encode()
    signature = hmac.new(secret.encode(), signing_input, hashlib.sha256).digest()
    return f'{header_segment}.{payload_segment}.{_b64url(signature)}'


def verify_access_token(token):
    secret = os.getenv('JWT_SECRET') or os.getenv('SECRET_KEY')
    if not secret:
        raise ValueError('JWT_SECRET is required')

    try:
        header_segment, payload_segment, signature_segment = token.split('.')
        signing_input = f'{header_segment}.{payload_segment}'.encode()
        expected = hmac.new(secret.encode(), signing_input, hashlib.sha256).digest()
        actual = _b64url_decode(signature_segment)
        if not hmac.compare_digest(expected, actual):
            return None

        payload = json.loads(_b64url_decode(payload_segment))
        if payload.get('exp', 0) < int(time.time()):
            return None
        return payload
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError):
        return None
