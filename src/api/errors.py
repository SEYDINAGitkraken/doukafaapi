from flask import current_app, jsonify
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import HTTPException
from werkzeug.http import HTTP_STATUS_CODES

from src import db
from src.api import bp


def error_response(status_code, message=None):
    payload = {'error': HTTP_STATUS_CODES.get(status_code, 'Unknown error')}
    if message:
        payload['message'] = message
    response = jsonify(payload)
    response.status_code = status_code
    return response


def bad_request(message):
    return error_response(400, message)


def rollback_session():
    try:
        db.session.rollback()
    except Exception:
        current_app.logger.exception('Failed to roll back database session')


@bp.app_errorhandler(HTTPException)
def handle_http_error(error):
    return error_response(error.code or 500, error.description)


@bp.app_errorhandler(SQLAlchemyError)
def handle_database_error(error):
    rollback_session()
    current_app.logger.exception('Database operation failed')
    return error_response(500, 'A database operation failed')


@bp.app_errorhandler(Exception)
def handle_unexpected_error(error):
    rollback_session()
    current_app.logger.exception('Unhandled exception')
    return error_response(500, 'An unexpected error occurred')
