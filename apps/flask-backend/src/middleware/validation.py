from functools import wraps
from flask import request, jsonify
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from werkzeug.datastructures import FileStorage
from src.config.config import config

def validate_file_upload(allowed_extensions: Optional[List[str]] = None):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'file' not in request.files:
                return jsonify({'error': 'No file provided'}), 400
            
            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            
            allowed = allowed_extensions or list(config.analytics.allowed_file_types)
            if not any(file.filename.lower().endswith(ext) for ext in allowed):
                return jsonify({'error': f'Invalid file type. Allowed: {", ".join(allowed)}'}), 400
            
            file.seek(0, 2)
            file_size = file.tell()
            file.seek(0)
            
            if file_size > config.analytics.max_file_size:
                max_mb = config.analytics.max_file_size / (1024 * 1024)
                return jsonify({'error': f'File too large. Maximum size: {max_mb}MB'}), 400
            
            return f(file, *args, **kwargs)
        return decorated_function
    return decorator

def validate_json_schema(schema: Dict[str, Any]):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            data = request.get_json()
            if not data:
                return jsonify({'error': 'No JSON data provided'}), 400
            
            errors = []
            for field, rules in schema.items():
                if rules.get('required', False) and field not in data:
                    errors.append(f'Field "{field}" is required')
                    continue
                
                if field in data:
                    value = data[field]
                    field_type = rules.get('type')
                    
                    if field_type and not isinstance(value, field_type):
                        errors.append(f'Field "{field}" must be of type {field_type.__name__}')
                    
                    if 'min' in rules and value < rules['min']:
                        errors.append(f'Field "{field}" must be >= {rules["min"]}')
                    
                    if 'max' in rules and value > rules['max']:
                        errors.append(f'Field "{field}" must be <= {rules["max"]}')
                    
                    if 'enum' in rules and value not in rules['enum']:
                        errors.append(f'Field "{field}" must be one of {rules["enum"]}')
            
            if errors:
                return jsonify({'errors': errors}), 400
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def validate_dataframe(min_rows: int = 1, required_columns: Optional[List[str]] = None):
    def decorator(f):
        @wraps(f)
        def decorated_function(df: pd.DataFrame, *args, **kwargs):
            if not isinstance(df, pd.DataFrame):
                return jsonify({'error': 'Invalid DataFrame'}), 400
            
            if len(df) < min_rows:
                return jsonify({'error': f'DataFrame must have at least {min_rows} rows'}), 400
            
            if required_columns:
                missing = set(required_columns) - set(df.columns)
                if missing:
                    return jsonify({'error': f'Missing required columns: {", ".join(missing)}'}), 400
            
            return f(df, *args, **kwargs)
        return decorated_function
    return decorator