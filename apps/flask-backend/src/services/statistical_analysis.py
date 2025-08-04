import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, Any, List, Optional, Tuple
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_squared_error
import warnings
warnings.filterwarnings('ignore')

class StatisticalAnalysis:
    @staticmethod
    def descriptive_statistics(df: pd.DataFrame, columns: Optional[List[str]] = None) -> Dict[str, Any]:
        if columns:
            df = df[columns]
        
        numeric_df = df.select_dtypes(include=[np.number])
        
        stats = {
            'summary': numeric_df.describe().to_dict(),
            'correlation_matrix': numeric_df.corr().to_dict(),
            'skewness': numeric_df.skew().to_dict(),
            'kurtosis': numeric_df.kurtosis().to_dict(),
            'missing_values': df.isnull().sum().to_dict(),
            'data_types': df.dtypes.astype(str).to_dict()
        }
        
        for col in numeric_df.columns:
            q1 = numeric_df[col].quantile(0.25)
            q3 = numeric_df[col].quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            outliers = numeric_df[(numeric_df[col] < lower_bound) | (numeric_df[col] > upper_bound)][col]
            
            stats['summary'][col]['outliers_count'] = len(outliers)
            stats['summary'][col]['outliers_percentage'] = (len(outliers) / len(numeric_df)) * 100
        
        return stats
    
    @staticmethod
    def correlation_analysis(df: pd.DataFrame, method: str = 'pearson',
                           threshold: float = 0.5) -> Dict[str, Any]:
        numeric_df = df.select_dtypes(include=[np.number])
        
        if method == 'pearson':
            corr_matrix = numeric_df.corr(method='pearson')
        elif method == 'spearman':
            corr_matrix = numeric_df.corr(method='spearman')
        elif method == 'kendall':
            corr_matrix = numeric_df.corr(method='kendall')
        else:
            corr_matrix = numeric_df.corr()
        
        strong_correlations = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                corr_value = corr_matrix.iloc[i, j]
                if abs(corr_value) >= threshold:
                    strong_correlations.append({
                        'variable1': corr_matrix.columns[i],
                        'variable2': corr_matrix.columns[j],
                        'correlation': corr_value,
                        'strength': 'strong' if abs(corr_value) >= 0.7 else 'moderate'
                    })
        
        return {
            'correlation_matrix': corr_matrix.to_dict(),
            'strong_correlations': strong_correlations,
            'method': method
        }
    
    @staticmethod
    def regression_analysis(df: pd.DataFrame, target: str, 
                          features: List[str]) -> Dict[str, Any]:
        X = df[features].values
        y = df[target].values
        
        X = X[~np.isnan(X).any(axis=1)]
        y = y[~np.isnan(y)]
        
        min_len = min(len(X), len(y))
        X = X[:min_len]
        y = y[:min_len]
        
        model = LinearRegression()
        model.fit(X, y)
        
        predictions = model.predict(X)
        r2 = r2_score(y, predictions)
        mse = mean_squared_error(y, predictions)
        rmse = np.sqrt(mse)
        
        residuals = y - predictions
        
        coefficients = {}
        for i, feature in enumerate(features):
            coefficients[feature] = {
                'coefficient': model.coef_[i],
                'importance': abs(model.coef_[i])
            }
        
        return {
            'r2_score': r2,
            'mse': mse,
            'rmse': rmse,
            'intercept': model.intercept_,
            'coefficients': coefficients,
            'residuals': {
                'mean': np.mean(residuals),
                'std': np.std(residuals),
                'min': np.min(residuals),
                'max': np.max(residuals)
            }
        }
    
    @staticmethod
    def clustering_analysis(df: pd.DataFrame, features: List[str], 
                          n_clusters: int = 3) -> Dict[str, Any]:
        X = df[features].values
        X = X[~np.isnan(X).any(axis=1)]
        
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        clusters = kmeans.fit_predict(X_scaled)
        
        inertia_scores = []
        silhouette_scores = []
        for k in range(2, min(10, len(X))):
            km = KMeans(n_clusters=k, random_state=42)
            km.fit(X_scaled)
            inertia_scores.append({'k': k, 'inertia': km.inertia_})
            
            if k < len(X):
                from sklearn.metrics import silhouette_score
                score = silhouette_score(X_scaled, km.labels_)
                silhouette_scores.append({'k': k, 'silhouette': score})
        
        cluster_stats = []
        for i in range(n_clusters):
            cluster_data = df[features].iloc[clusters == i]
            cluster_stats.append({
                'cluster_id': i,
                'size': len(cluster_data),
                'percentage': (len(cluster_data) / len(df)) * 100,
                'centroid': kmeans.cluster_centers_[i].tolist(),
                'summary': cluster_data.describe().to_dict()
            })
        
        return {
            'n_clusters': n_clusters,
            'inertia': kmeans.inertia_,
            'cluster_centers': kmeans.cluster_centers_.tolist(),
            'cluster_stats': cluster_stats,
            'elbow_data': inertia_scores,
            'silhouette_scores': silhouette_scores
        }
    
    @staticmethod
    def pca_analysis(df: pd.DataFrame, features: List[str], 
                    n_components: Optional[int] = None) -> Dict[str, Any]:
        X = df[features].values
        X = X[~np.isnan(X).any(axis=1)]
        
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        if n_components is None:
            n_components = min(len(features), len(X))
        
        pca = PCA(n_components=n_components)
        X_pca = pca.fit_transform(X_scaled)
        
        components_info = []
        cumulative_variance = 0
        for i in range(n_components):
            variance_ratio = pca.explained_variance_ratio_[i]
            cumulative_variance += variance_ratio
            
            component_weights = {}
            for j, feature in enumerate(features):
                component_weights[feature] = pca.components_[i, j]
            
            components_info.append({
                'component': f'PC{i+1}',
                'explained_variance': pca.explained_variance_[i],
                'explained_variance_ratio': variance_ratio,
                'cumulative_variance_ratio': cumulative_variance,
                'weights': component_weights
            })
        
        return {
            'n_components': n_components,
            'total_explained_variance': sum(pca.explained_variance_ratio_),
            'components': components_info,
            'transformed_shape': X_pca.shape
        }
    
    @staticmethod
    def time_series_analysis(df: pd.DataFrame, date_column: str, 
                           value_column: str, period: int = 12) -> Dict[str, Any]:
        df_ts = df[[date_column, value_column]].copy()
        df_ts[date_column] = pd.to_datetime(df_ts[date_column])
        df_ts = df_ts.sort_values(date_column)
        df_ts.set_index(date_column, inplace=True)
        
        from statsmodels.tsa.seasonal import seasonal_decompose
        
        try:
            decomposition = seasonal_decompose(df_ts[value_column], model='additive', period=period)
            
            trend = decomposition.trend.dropna()
            seasonal = decomposition.seasonal.dropna()
            residual = decomposition.resid.dropna()
            
            result = {
                'trend': {
                    'mean': trend.mean(),
                    'std': trend.std(),
                    'direction': 'increasing' if trend.iloc[-1] > trend.iloc[0] else 'decreasing'
                },
                'seasonality': {
                    'period': period,
                    'strength': seasonal.std(),
                    'peaks': seasonal.nlargest(3).index.tolist()
                },
                'residuals': {
                    'mean': residual.mean(),
                    'std': residual.std(),
                    'autocorrelation': residual.autocorr()
                },
                'statistics': {
                    'mean': df_ts[value_column].mean(),
                    'std': df_ts[value_column].std(),
                    'min': df_ts[value_column].min(),
                    'max': df_ts[value_column].max()
                }
            }
        except:
            result = {
                'error': 'Unable to perform seasonal decomposition',
                'statistics': {
                    'mean': df_ts[value_column].mean(),
                    'std': df_ts[value_column].std(),
                    'min': df_ts[value_column].min(),
                    'max': df_ts[value_column].max()
                }
            }
        
        return result