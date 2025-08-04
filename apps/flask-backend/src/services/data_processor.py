import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Union
import json
from io import StringIO, BytesIO
from werkzeug.datastructures import FileStorage
from src.models.data_models import DataColumn, DataType, Dataset
from src.middleware.error_handler import ProcessingError
import uuid

class DataProcessor:
    @staticmethod
    def read_file(file: FileStorage) -> pd.DataFrame:
        filename = file.filename.lower()
        
        try:
            if filename.endswith('.csv'):
                return pd.read_csv(file)
            elif filename.endswith('.json'):
                data = json.load(file)
                return pd.DataFrame(data)
            elif filename.endswith('.xlsx') or filename.endswith('.xls'):
                return pd.read_excel(file)
            elif filename.endswith('.parquet'):
                return pd.read_parquet(file)
            else:
                raise ProcessingError(f"Unsupported file format: {filename}")
        except Exception as e:
            raise ProcessingError(f"Error reading file: {str(e)}")
    
    @staticmethod
    def infer_data_types(df: pd.DataFrame) -> Dict[str, DataType]:
        type_mapping = {}
        
        for column in df.columns:
            dtype = df[column].dtype
            
            if pd.api.types.is_numeric_dtype(dtype):
                type_mapping[column] = DataType.NUMERIC
            elif pd.api.types.is_datetime64_any_dtype(dtype):
                type_mapping[column] = DataType.DATETIME
            elif pd.api.types.is_bool_dtype(dtype):
                type_mapping[column] = DataType.BOOLEAN
            elif pd.api.types.is_categorical_dtype(dtype):
                type_mapping[column] = DataType.CATEGORICAL
            else:
                unique_ratio = df[column].nunique() / len(df)
                if unique_ratio < 0.5:
                    type_mapping[column] = DataType.CATEGORICAL
                else:
                    type_mapping[column] = DataType.TEXT
        
        return type_mapping
    
    @staticmethod
    def create_dataset_metadata(df: pd.DataFrame, name: str) -> Dataset:
        type_mapping = DataProcessor.infer_data_types(df)
        
        columns = []
        for col_name in df.columns:
            # Convert numpy types to Python native types for JSON serialization
            unique_values = int(df[col_name].nunique())
            missing_count = int(df[col_name].isnull().sum())
            
            # Convert sample values to native Python types
            sample_values = df[col_name].dropna().head(5).tolist()
            # Handle numpy types in sample values
            sample_values = [
                float(v) if pd.api.types.is_float_dtype(type(v)) else
                int(v) if pd.api.types.is_integer_dtype(type(v)) else
                bool(v) if pd.api.types.is_bool_dtype(type(v)) else
                str(v) for v in sample_values
            ]
            
            column = DataColumn(
                name=col_name,
                dtype=type_mapping[col_name],
                nullable=bool(df[col_name].isnull().any()),
                unique_values=unique_values,
                missing_count=missing_count,
                sample_values=sample_values
            )
            columns.append(column)
        
        dataset = Dataset(
            id=str(uuid.uuid4()),
            name=name,
            columns=columns,
            row_count=len(df),
            metadata={
                'memory_usage': df.memory_usage(deep=True).sum(),
                'shape': df.shape
            }
        )
        
        return dataset
    
    @staticmethod
    def clean_data(df: pd.DataFrame, options: Dict[str, Any]) -> pd.DataFrame:
        df_cleaned = df.copy()
        
        if options.get('drop_na', False):
            df_cleaned = df_cleaned.dropna()
        
        if options.get('fill_na'):
            fill_value = options['fill_na']
            df_cleaned = df_cleaned.fillna(fill_value)
        
        if options.get('drop_duplicates', False):
            df_cleaned = df_cleaned.drop_duplicates()
        
        if options.get('normalize'):
            numeric_cols = df_cleaned.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                if options['normalize'] == 'minmax':
                    min_val = df_cleaned[col].min()
                    max_val = df_cleaned[col].max()
                    if max_val != min_val:
                        df_cleaned[col] = (df_cleaned[col] - min_val) / (max_val - min_val)
                elif options['normalize'] == 'zscore':
                    mean = df_cleaned[col].mean()
                    std = df_cleaned[col].std()
                    if std != 0:
                        df_cleaned[col] = (df_cleaned[col] - mean) / std
        
        return df_cleaned
    
    @staticmethod
    def filter_data(df: pd.DataFrame, filters: List[Dict[str, Any]]) -> pd.DataFrame:
        df_filtered = df.copy()
        
        for filter_rule in filters:
            column = filter_rule.get('column')
            operator = filter_rule.get('operator')
            value = filter_rule.get('value')
            
            if column not in df_filtered.columns:
                continue
            
            if operator == 'eq':
                df_filtered = df_filtered[df_filtered[column] == value]
            elif operator == 'ne':
                df_filtered = df_filtered[df_filtered[column] != value]
            elif operator == 'gt':
                df_filtered = df_filtered[df_filtered[column] > value]
            elif operator == 'gte':
                df_filtered = df_filtered[df_filtered[column] >= value]
            elif operator == 'lt':
                df_filtered = df_filtered[df_filtered[column] < value]
            elif operator == 'lte':
                df_filtered = df_filtered[df_filtered[column] <= value]
            elif operator == 'in':
                df_filtered = df_filtered[df_filtered[column].isin(value)]
            elif operator == 'not_in':
                df_filtered = df_filtered[~df_filtered[column].isin(value)]
            elif operator == 'contains':
                df_filtered = df_filtered[df_filtered[column].str.contains(value, na=False)]
            elif operator == 'starts_with':
                df_filtered = df_filtered[df_filtered[column].str.startswith(value, na=False)]
            elif operator == 'ends_with':
                df_filtered = df_filtered[df_filtered[column].str.endswith(value, na=False)]
        
        return df_filtered
    
    @staticmethod
    def aggregate_data(df: pd.DataFrame, group_by: List[str], 
                      aggregations: Dict[str, List[str]]) -> pd.DataFrame:
        agg_dict = {}
        for column, functions in aggregations.items():
            if column in df.columns:
                agg_dict[column] = functions
        
        if not agg_dict:
            raise ProcessingError("No valid columns for aggregation")
        
        if group_by:
            valid_groups = [col for col in group_by if col in df.columns]
            if valid_groups:
                return df.groupby(valid_groups).agg(agg_dict).reset_index()
        
        return df.agg(agg_dict).to_frame().T