import json
import numpy as np
import pandas as pd
from datetime import datetime, date
from decimal import Decimal

class NumpyJSONEncoder(json.JSONEncoder):
    """Custom JSON encoder to handle numpy and pandas types"""
    
    def default(self, obj):
        # Handle numpy integer types
        if isinstance(obj, (np.integer, np.int64, np.int32, np.int16, np.int8)):
            return int(obj)
        
        # Handle numpy float types
        if isinstance(obj, (np.floating, np.float64, np.float32, np.float16)):
            return float(obj)
        
        # Handle numpy boolean
        if isinstance(obj, np.bool_):
            return bool(obj)
        
        # Handle numpy arrays
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        
        # Handle pandas Series
        if isinstance(obj, pd.Series):
            return obj.tolist()
        
        # Handle pandas DataFrame
        if isinstance(obj, pd.DataFrame):
            return obj.to_dict('records')
        
        # Handle pandas Timestamp
        if isinstance(obj, pd.Timestamp):
            return obj.isoformat()
        
        # Handle datetime
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        
        # Handle Decimal
        if isinstance(obj, Decimal):
            return float(obj)
        
        # Handle pandas NA
        if pd.isna(obj):
            return None
        
        return super().default(obj)

def jsonify_with_numpy(data):
    """Helper function to jsonify data containing numpy/pandas types"""
    from flask import Response
    return Response(
        json.dumps(data, cls=NumpyJSONEncoder),
        mimetype='application/json'
    )