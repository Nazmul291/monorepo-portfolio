import pandas as pd
import numpy as np
from typing import List, Dict, Any, Union, Optional
import re
from datetime import datetime, timezone

class DataHelpers:
    @staticmethod
    def detect_outliers_iqr(data: pd.Series, multiplier: float = 1.5) -> pd.Series:
        Q1 = data.quantile(0.25)
        Q3 = data.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - multiplier * IQR
        upper_bound = Q3 + multiplier * IQR
        return (data < lower_bound) | (data > upper_bound)
    
    @staticmethod
    def detect_outliers_zscore(data: pd.Series, threshold: float = 3) -> pd.Series:
        z_scores = np.abs((data - data.mean()) / data.std())
        return z_scores > threshold
    
    @staticmethod
    def encode_categorical(df: pd.DataFrame, columns: List[str],
                         method: str = 'label') -> pd.DataFrame:
        df_encoded = df.copy()
        
        for col in columns:
            if col not in df.columns:
                continue
            
            if method == 'label':
                from sklearn.preprocessing import LabelEncoder
                le = LabelEncoder()
                df_encoded[col] = le.fit_transform(df[col].astype(str))
            elif method == 'onehot':
                dummies = pd.get_dummies(df[col], prefix=col)
                df_encoded = pd.concat([df_encoded.drop(col, axis=1), dummies], axis=1)
        
        return df_encoded
    
    @staticmethod
    def handle_missing_data(df: pd.DataFrame, strategy: str = 'mean',
                          columns: Optional[List[str]] = None) -> pd.DataFrame:
        df_filled = df.copy()
        
        if columns is None:
            columns = df.columns.tolist()
        
        for col in columns:
            if col not in df.columns:
                continue
            
            if df[col].isnull().any():
                if strategy == 'mean' and pd.api.types.is_numeric_dtype(df[col]):
                    df_filled[col].fillna(df[col].mean(), inplace=True)
                elif strategy == 'median' and pd.api.types.is_numeric_dtype(df[col]):
                    df_filled[col].fillna(df[col].median(), inplace=True)
                elif strategy == 'mode':
                    df_filled[col].fillna(df[col].mode()[0] if not df[col].mode().empty else np.nan, inplace=True)
                elif strategy == 'forward':
                    df_filled[col].fillna(method='ffill', inplace=True)
                elif strategy == 'backward':
                    df_filled[col].fillna(method='bfill', inplace=True)
                elif strategy == 'interpolate' and pd.api.types.is_numeric_dtype(df[col]):
                    df_filled[col].interpolate(inplace=True)
        
        return df_filled
    
    @staticmethod
    def scale_features(df: pd.DataFrame, columns: List[str],
                      method: str = 'standard') -> pd.DataFrame:
        df_scaled = df.copy()
        
        if method == 'standard':
            from sklearn.preprocessing import StandardScaler
            scaler = StandardScaler()
            df_scaled[columns] = scaler.fit_transform(df[columns])
        elif method == 'minmax':
            from sklearn.preprocessing import MinMaxScaler
            scaler = MinMaxScaler()
            df_scaled[columns] = scaler.fit_transform(df[columns])
        elif method == 'robust':
            from sklearn.preprocessing import RobustScaler
            scaler = RobustScaler()
            df_scaled[columns] = scaler.fit_transform(df[columns])
        
        return df_scaled
    
    @staticmethod
    def create_time_features(df: pd.DataFrame, date_column: str) -> pd.DataFrame:
        df_time = df.copy()
        df_time[date_column] = pd.to_datetime(df_time[date_column])
        
        df_time[f'{date_column}_year'] = df_time[date_column].dt.year
        df_time[f'{date_column}_month'] = df_time[date_column].dt.month
        df_time[f'{date_column}_day'] = df_time[date_column].dt.day
        df_time[f'{date_column}_dayofweek'] = df_time[date_column].dt.dayofweek
        df_time[f'{date_column}_quarter'] = df_time[date_column].dt.quarter
        df_time[f'{date_column}_weekofyear'] = df_time[date_column].dt.isocalendar().week
        df_time[f'{date_column}_is_weekend'] = df_time[date_column].dt.dayofweek.isin([5, 6]).astype(int)
        
        return df_time
    
    @staticmethod
    def validate_dataframe(df: pd.DataFrame, schema: Dict[str, Any]) -> List[str]:
        errors = []
        
        for column, rules in schema.items():
            if column not in df.columns:
                if rules.get('required', False):
                    errors.append(f"Required column '{column}' is missing")
                continue
            
            col_data = df[column]
            
            if 'dtype' in rules:
                expected_dtype = rules['dtype']
                if not pd.api.types.is_dtype_equal(col_data.dtype, expected_dtype):
                    errors.append(f"Column '{column}' has dtype {col_data.dtype}, expected {expected_dtype}")
            
            if 'min' in rules:
                if (col_data < rules['min']).any():
                    errors.append(f"Column '{column}' has values below minimum {rules['min']}")
            
            if 'max' in rules:
                if (col_data > rules['max']).any():
                    errors.append(f"Column '{column}' has values above maximum {rules['max']}")
            
            if 'unique' in rules and rules['unique']:
                if col_data.duplicated().any():
                    errors.append(f"Column '{column}' has duplicate values")
            
            if 'pattern' in rules:
                pattern = re.compile(rules['pattern'])
                invalid = ~col_data.astype(str).apply(lambda x: bool(pattern.match(x)))
                if invalid.any():
                    errors.append(f"Column '{column}' has values not matching pattern {rules['pattern']}")
        
        return errors
    
    @staticmethod
    def bin_continuous(data: pd.Series, n_bins: int = 5,
                      method: str = 'equal_width') -> pd.Series:
        if method == 'equal_width':
            return pd.cut(data, bins=n_bins)
        elif method == 'equal_frequency':
            return pd.qcut(data, q=n_bins, duplicates='drop')
        elif method == 'kmeans':
            from sklearn.cluster import KMeans
            kmeans = KMeans(n_clusters=n_bins, random_state=42)
            bins = kmeans.fit_predict(data.values.reshape(-1, 1))
            return pd.Series(bins, index=data.index)
        else:
            return pd.cut(data, bins=n_bins)
    
    @staticmethod
    def generate_summary_report(df: pd.DataFrame) -> Dict[str, Any]:
        report = {
            'shape': df.shape,
            'memory_usage': df.memory_usage(deep=True).sum() / 1024**2,  # MB
            'columns': {},
            'duplicates': df.duplicated().sum(),
            'missing_data': {}
        }
        
        for col in df.columns:
            col_info = {
                'dtype': str(df[col].dtype),
                'unique_values': df[col].nunique(),
                'missing_count': df[col].isnull().sum(),
                'missing_percentage': (df[col].isnull().sum() / len(df)) * 100
            }
            
            if pd.api.types.is_numeric_dtype(df[col]):
                col_info.update({
                    'mean': df[col].mean(),
                    'std': df[col].std(),
                    'min': df[col].min(),
                    'max': df[col].max(),
                    'median': df[col].median()
                })
            
            report['columns'][col] = col_info
        
        report['missing_data'] = {
            'total_missing': df.isnull().sum().sum(),
            'columns_with_missing': df.columns[df.isnull().any()].tolist(),
            'rows_with_missing': df.isnull().any(axis=1).sum()
        }
        
        return report