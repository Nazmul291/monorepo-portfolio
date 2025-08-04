from flask import Blueprint, request, jsonify, send_file
import pandas as pd
import numpy as np
import io
from typing import Dict
from src.services.data_processor import DataProcessor
from src.services.statistical_analysis import StatisticalAnalysis
from src.services.business_metrics import BusinessMetrics
from src.analytics.visualization import VisualizationService
from src.middleware.validation import validate_file_upload, validate_json_schema
from src.middleware.cache import cache_response, invalidate_cache
from src.middleware.error_handler import ProcessingError, ValidationError
import uuid

analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/analytics')

datasets_store: Dict[str, pd.DataFrame] = {}

@analytics_bp.route('/upload', methods=['POST'])
@validate_file_upload()
def upload_dataset(file):
    try:
        df = DataProcessor.read_file(file)
        dataset_id = str(uuid.uuid4())
        datasets_store[dataset_id] = df
        
        metadata = DataProcessor.create_dataset_metadata(df, file.filename)
        
        return jsonify({
            'dataset_id': dataset_id,
            'metadata': {
                'id': metadata.id,
                'name': metadata.name,
                'row_count': metadata.row_count,
                'columns': [
                    {
                        'name': col.name,
                        'dtype': col.dtype.value,
                        'missing_count': int(col.missing_count),
                        'unique_values': int(col.unique_values),
                        'nullable': bool(col.nullable),
                        'sample_values': col.sample_values[:3]  # Limit samples in response
                    } for col in metadata.columns
                ]
            }
        }), 201
    except Exception as e:
        raise ProcessingError(str(e))

@analytics_bp.route('/datasets/<dataset_id>/preview', methods=['GET'])
@cache_response(ttl=300)
def preview_dataset(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    df = datasets_store[dataset_id]
    n_rows = request.args.get('rows', 10, type=int)
    
    # Convert DataFrame to records and handle numpy types
    head_data = df.head(n_rows).to_dict('records')
    # Convert numpy types to Python types
    for record in head_data:
        for key, value in record.items():
            if hasattr(value, 'item'):  # numpy scalar
                record[key] = value.item()
            elif pd.isna(value):
                record[key] = None
    
    preview_data = {
        'head': head_data,
        'shape': list(df.shape),  # Convert tuple to list
        'columns': df.columns.tolist(),
        'dtypes': df.dtypes.astype(str).to_dict()
    }
    
    return jsonify(preview_data), 200

@analytics_bp.route('/datasets/<dataset_id>/statistics', methods=['POST'])
@validate_json_schema({
    'columns': {'type': list, 'required': False}
})
def get_statistics(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    df = datasets_store[dataset_id]
    data = request.get_json()
    columns = data.get('columns')
    
    stats = StatisticalAnalysis.descriptive_statistics(df, columns)
    return jsonify(stats), 200

@analytics_bp.route('/datasets/<dataset_id>/correlation', methods=['POST'])
@validate_json_schema({
    'method': {'type': str, 'enum': ['pearson', 'spearman', 'kendall'], 'required': False},
    'threshold': {'type': float, 'min': 0, 'max': 1, 'required': False}
})
def correlation_analysis(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    df = datasets_store[dataset_id]
    data = request.get_json() or {}
    
    result = StatisticalAnalysis.correlation_analysis(
        df,
        method=data.get('method', 'pearson'),
        threshold=data.get('threshold', 0.5)
    )
    
    return jsonify(result), 200

@analytics_bp.route('/datasets/<dataset_id>/regression', methods=['POST'])
@validate_json_schema({
    'target': {'type': str, 'required': True},
    'features': {'type': list, 'required': True}
})
def regression_analysis(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    df = datasets_store[dataset_id]
    data = request.get_json()
    
    result = StatisticalAnalysis.regression_analysis(
        df,
        target=data['target'],
        features=data['features']
    )
    
    return jsonify(result), 200

@analytics_bp.route('/datasets/<dataset_id>/clustering', methods=['POST'])
@validate_json_schema({
    'features': {'type': list, 'required': True},
    'n_clusters': {'type': int, 'min': 2, 'max': 20, 'required': False}
})
def clustering_analysis(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    df = datasets_store[dataset_id]
    data = request.get_json()
    
    result = StatisticalAnalysis.clustering_analysis(
        df,
        features=data['features'],
        n_clusters=data.get('n_clusters', 3)
    )
    
    return jsonify(result), 200

@analytics_bp.route('/datasets/<dataset_id>/pca', methods=['POST'])
@validate_json_schema({
    'features': {'type': list, 'required': True},
    'n_components': {'type': int, 'min': 1, 'required': False}
})
def pca_analysis(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    df = datasets_store[dataset_id]
    data = request.get_json()
    
    result = StatisticalAnalysis.pca_analysis(
        df,
        features=data['features'],
        n_components=data.get('n_components')
    )
    
    return jsonify(result), 200

@analytics_bp.route('/datasets/<dataset_id>/conversion', methods=['POST'])
@validate_json_schema({
    'action_column': {'type': str, 'required': True},
    'total_column': {'type': str, 'required': False},
    'group_by': {'type': list, 'required': False}
})
def calculate_conversion(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    df = datasets_store[dataset_id]
    data = request.get_json()
    
    result = BusinessMetrics.calculate_conversion_rate(
        df,
        action_column=data['action_column'],
        total_column=data.get('total_column'),
        group_by=data.get('group_by')
    )
    
    return jsonify(result), 200

@analytics_bp.route('/datasets/<dataset_id>/funnel', methods=['POST'])
@validate_json_schema({
    'funnel_stages': {'type': list, 'required': True},
    'user_id_column': {'type': str, 'required': False}
})
def calculate_funnel(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    df = datasets_store[dataset_id]
    data = request.get_json()
    
    result = BusinessMetrics.calculate_funnel_metrics(
        df,
        funnel_stages=data['funnel_stages'],
        user_id_column=data.get('user_id_column')
    )
    
    return jsonify(result), 200

@analytics_bp.route('/datasets/<dataset_id>/churn', methods=['POST'])
@validate_json_schema({
    'active_column': {'type': str, 'required': True},
    'date_column': {'type': str, 'required': False},
    'user_column': {'type': str, 'required': False}
})
def calculate_churn(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    df = datasets_store[dataset_id]
    data = request.get_json()
    
    result = BusinessMetrics.calculate_churn_metrics(
        df,
        active_column=data['active_column'],
        date_column=data.get('date_column'),
        user_column=data.get('user_column')
    )
    
    return jsonify(result), 200

@analytics_bp.route('/datasets/<dataset_id>/ltv', methods=['POST'])
@validate_json_schema({
    'revenue_column': {'type': str, 'required': True},
    'user_column': {'type': str, 'required': True},
    'date_column': {'type': str, 'required': False},
    'cost_column': {'type': str, 'required': False}
})
def calculate_ltv(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    df = datasets_store[dataset_id]
    data = request.get_json()
    
    result = BusinessMetrics.calculate_ltv_metrics(
        df,
        revenue_column=data['revenue_column'],
        user_column=data['user_column'],
        date_column=data.get('date_column'),
        cost_column=data.get('cost_column')
    )
    
    return jsonify(result), 200

@analytics_bp.route('/datasets/<dataset_id>/visualize', methods=['POST'])
@validate_json_schema({
    'type': {'type': str, 'required': True,
             'enum': ['histogram', 'scatter', 'line', 'bar', 'box', 'heatmap', 'pie', '3d_scatter', 'violin']},
    'config': {'type': dict, 'required': True}
})
def create_visualization(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    df = datasets_store[dataset_id]
    data = request.get_json()
    viz_type = data['type']
    config = data['config']
    
    viz_service = VisualizationService()
    
    try:
        # Validate columns exist in dataframe
        for key, value in config.items():
            if key.endswith('_col') or key == 'column':
                if value and value not in df.columns:
                    available_cols = df.columns.tolist()
                    raise ValidationError(
                        f"Column '{value}' not found in dataset. "
                        f"Available columns: {', '.join(available_cols)}"
                    )
            elif key == 'columns':
                if isinstance(value, list):
                    missing_cols = [col for col in value if col not in df.columns]
                    if missing_cols:
                        available_cols = df.columns.tolist()
                        raise ValidationError(
                            f"Columns {missing_cols} not found in dataset. "
                            f"Available columns: {', '.join(available_cols)}"
                        )
            elif key == 'y_cols':
                if isinstance(value, list):
                    missing_cols = [col for col in value if col not in df.columns]
                    if missing_cols:
                        available_cols = df.columns.tolist()
                        raise ValidationError(
                            f"Y columns {missing_cols} not found in dataset. "
                            f"Available columns: {', '.join(available_cols)}"
                        )
        
        if viz_type == 'histogram':
            result = viz_service.create_histogram(df, **config)
        elif viz_type == 'scatter':
            result = viz_service.create_scatter_plot(df, **config)
        elif viz_type == 'line':
            result = viz_service.create_line_chart(df, **config)
        elif viz_type == 'bar':
            result = viz_service.create_bar_chart(df, **config)
        elif viz_type == 'box':
            result = viz_service.create_box_plot(df, **config)
        elif viz_type == 'heatmap':
            result = viz_service.create_heatmap(df, **config)
        elif viz_type == 'pie':
            result = viz_service.create_pie_chart(df, **config)
        elif viz_type == '3d_scatter':
            result = viz_service.create_3d_scatter(df, **config)
        elif viz_type == 'violin':
            result = viz_service.create_violin_plot(df, **config)
        else:
            raise ValidationError(f'Unsupported visualization type: {viz_type}')
        
        return jsonify(result), 200
    except ValidationError as e:
        raise e
    except KeyError as e:
        raise ProcessingError(f"Missing required configuration parameter: {str(e)}")
    except ValueError as e:
        raise ProcessingError(f"Invalid value in configuration: {str(e)}")
    except Exception as e:
        raise ProcessingError(f"Visualization error: {str(e)}")

@analytics_bp.route('/datasets/<dataset_id>/process', methods=['POST'])
@validate_json_schema({
    'operations': {'type': list, 'required': True}
})
def process_data(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    df = datasets_store[dataset_id]
    data = request.get_json()
    
    processed_df = df.copy()
    
    for operation in data['operations']:
        op_type = operation.get('type')
        
        if op_type == 'clean':
            processed_df = DataProcessor.clean_data(processed_df, operation.get('options', {}))
        elif op_type == 'filter':
            processed_df = DataProcessor.filter_data(processed_df, operation.get('filters', []))
        elif op_type == 'aggregate':
            processed_df = DataProcessor.aggregate_data(
                processed_df,
                operation.get('group_by', []),
                operation.get('aggregations', {})
            )
        else:
            raise ValidationError(f'Unknown operation type: {op_type}')
    
    new_dataset_id = str(uuid.uuid4())
    datasets_store[new_dataset_id] = processed_df
    
    return jsonify({
        'new_dataset_id': new_dataset_id,
        'shape': processed_df.shape,
        'operations_applied': len(data['operations'])
    }), 200

@analytics_bp.route('/datasets/<dataset_id>/export', methods=['GET'])
def export_dataset(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    df = datasets_store[dataset_id]
    format_type = request.args.get('format', 'csv')
    
    if format_type == 'csv':
        output = io.StringIO()
        df.to_csv(output, index=False)
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'dataset_{dataset_id}.csv'
        )
    elif format_type == 'json':
        return jsonify(df.to_dict('records')), 200
    elif format_type == 'excel':
        output = io.BytesIO()
        df.to_excel(output, index=False, engine='openpyxl')
        output.seek(0)
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'dataset_{dataset_id}.xlsx'
        )
    else:
        return jsonify({'error': f'Unsupported format: {format_type}'}), 400

@analytics_bp.route('/datasets', methods=['GET'])
def list_datasets():
    datasets = []
    for dataset_id, df in datasets_store.items():
        datasets.append({
            'id': dataset_id,
            'shape': list(df.shape),  # Convert tuple to list
            'columns': df.columns.tolist(),
            'memory_usage': int(df.memory_usage(deep=True).sum())  # Convert to int
        })
    
    return jsonify({'datasets': datasets}), 200

@analytics_bp.route('/datasets/<dataset_id>', methods=['DELETE'])
def delete_dataset(dataset_id: str):
    if dataset_id not in datasets_store:
        return jsonify({'error': 'Dataset not found'}), 404
    
    del datasets_store[dataset_id]
    invalidate_cache(dataset_id)
    
    return jsonify({'message': 'Dataset deleted successfully'}), 200

@analytics_bp.route('/cache/stats', methods=['GET'])
def cache_stats():
    from src.middleware.cache import cache_manager
    return jsonify(cache_manager.stats()), 200

@analytics_bp.route('/cache/clear', methods=['POST'])
def clear_cache():
    invalidate_cache()
    return jsonify({'message': 'Cache cleared successfully'}), 200