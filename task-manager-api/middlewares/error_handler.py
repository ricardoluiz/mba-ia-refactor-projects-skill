from flask import jsonify

class AppError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def app_error(error):
        return jsonify({'error': error.message}), error.status

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Recurso não encontrado'}), 404
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'error': 'Requisição inválida'}), 400
    @app.errorhandler(500)
    def server_error(error):
        app.logger.error('Unhandled application error')
        return jsonify({'error': 'Erro interno'}), 500
