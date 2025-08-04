from flask import jsonify, current_app
from werkzeug.exceptions import HTTPException
import traceback
from typing import Tuple, Dict, Any
import logging

logger = logging.getLogger(__name__)

class DataAnalysisError(Exception):
    def __init__(self, message: str, status_code: int = 400, payload: Dict[str, Any] = None):
        super().__init__()
        self.message = message
        self.status_code = status_code
        self.payload = payload or {}

class ValidationError(DataAnalysisError):
    def __init__(self, message: str, field: str = None):
        super().__init__(message, 400)
        if field:
            self.payload['field'] = field

class ProcessingError(DataAnalysisError):
    def __init__(self, message: str, dataset_id: str = None):
        super().__init__(message, 422)
        if dataset_id:
            self.payload['dataset_id'] = dataset_id

class ResourceNotFoundError(DataAnalysisError):
    def __init__(self, resource: str, identifier: str):
        message = f'{resource} with id "{identifier}" not found'
        super().__init__(message, 404)
        self.payload = {'resource': resource, 'id': identifier}

def handle_error(error: Exception) -> Tuple[Dict[str, Any], int]:
    if isinstance(error, DataAnalysisError):
        response = {
            'error': error.message,
            'type': error.__class__.__name__,
            **error.payload
        }
        return jsonify(response), error.status_code
    
    if isinstance(error, HTTPException):
        response = {
            'error': error.description,
            'type': 'HTTPException'
        }
        return jsonify(response), error.code
    
    if isinstance(error, ValueError):
        response = {
            'error': str(error),
            'type': 'ValueError'
        }
        return jsonify(response), 400
    
    logger.error(f'Unhandled error: {str(error)}')
    logger.error(traceback.format_exc())
    
    if current_app.debug:
        response = {
            'error': str(error),
            'type': error.__class__.__name__,
            'traceback': traceback.format_exc().split('\n')
        }
    else:
        response = {
            'error': 'An internal server error occurred',
            'type': 'InternalServerError'
        }
    
    return jsonify(response), 500

def register_error_handlers(app):
    @app.errorhandler(DataAnalysisError)
    def handle_data_analysis_error(error):
        return handle_error(error)
    
    @app.errorhandler(ValueError)
    def handle_value_error(error):
        return handle_error(error)
    
    @app.errorhandler(Exception)
    def handle_generic_error(error):
        return handle_error(error)
    
    @app.errorhandler(404)
    def handle_404(error):
        return jsonify({'error': 'Resource not found', 'type': 'NotFound'}), 404
    
    @app.errorhandler(500)
    def handle_500(error):
        return handle_error(error)