from functools import wraps

from flask import jsonify, request

from services.auth_service import verify_access_token


def require_auth(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        authorization = request.headers.get('Authorization', '')
        scheme, _, token = authorization.partition(' ')
        if scheme.lower() != 'bearer' or not token:
            return jsonify({'error': 'Autenticação obrigatória'}), 401

        payload = verify_access_token(token)
        if payload is None:
            return jsonify({'error': 'Token inválido ou expirado'}), 401

        request.auth = payload
        return view(*args, **kwargs)

    return wrapped
