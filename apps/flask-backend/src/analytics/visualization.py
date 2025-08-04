import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, Any, List, Optional
import json

class VisualizationService:
    @staticmethod
    def create_histogram(df: pd.DataFrame, column: str, bins: int = 20) -> Dict[str, Any]:
        fig = go.Figure(data=[
            go.Histogram(
                x=df[column],
                nbinsx=bins,
                name=column,
                marker_color='#1f77b4'
            )
        ])
        
        fig.update_layout(
            title=f'Distribution of {column}',
            xaxis_title=column,
            yaxis_title='Frequency',
            showlegend=False,
            height=400
        )
        
        return json.loads(fig.to_json())
    
    @staticmethod
    def create_scatter_plot(df: pd.DataFrame, x_col: str, y_col: str,
                          color_col: Optional[str] = None,
                          size_col: Optional[str] = None) -> Dict[str, Any]:
        fig = px.scatter(
            df, 
            x=x_col, 
            y=y_col,
            color=color_col,
            size=size_col,
            title=f'{y_col} vs {x_col}'
        )
        
        fig.update_layout(height=400)
        
        return json.loads(fig.to_json())
    
    @staticmethod
    def create_line_chart(df: pd.DataFrame, x_col: str, y_cols: List[str]) -> Dict[str, Any]:
        fig = go.Figure()
        
        for y_col in y_cols:
            fig.add_trace(go.Scatter(
                x=df[x_col],
                y=df[y_col],
                mode='lines+markers',
                name=y_col
            ))
        
        fig.update_layout(
            title='Time Series Plot',
            xaxis_title=x_col,
            yaxis_title='Values',
            height=400
        )
        
        return json.loads(fig.to_json())
    
    @staticmethod
    def create_bar_chart(df: pd.DataFrame, x_col: str, y_col: str,
                        orientation: str = 'v') -> Dict[str, Any]:
        if orientation == 'v':
            fig = go.Figure(data=[
                go.Bar(x=df[x_col], y=df[y_col], marker_color='#2ca02c')
            ])
        else:
            fig = go.Figure(data=[
                go.Bar(x=df[y_col], y=df[x_col], orientation='h', marker_color='#2ca02c')
            ])
        
        fig.update_layout(
            title=f'{y_col} by {x_col}',
            xaxis_title=x_col if orientation == 'v' else y_col,
            yaxis_title=y_col if orientation == 'v' else x_col,
            height=400
        )
        
        return json.loads(fig.to_json())
    
    @staticmethod
    def create_box_plot(df: pd.DataFrame, columns: List[str],
                       group_by: Optional[str] = None) -> Dict[str, Any]:
        fig = go.Figure()
        
        if group_by and group_by in df.columns:
            for group in df[group_by].unique():
                group_df = df[df[group_by] == group]
                for col in columns:
                    if col in group_df.columns:
                        fig.add_trace(go.Box(
                            y=group_df[col],
                            name=f'{col} ({group})',
                            boxmean='sd'
                        ))
        else:
            for col in columns:
                if col in df.columns:
                    fig.add_trace(go.Box(
                        y=df[col],
                        name=col,
                        boxmean='sd'
                    ))
        
        fig.update_layout(
            title='Box Plot Analysis',
            yaxis_title='Values',
            height=400
        )
        
        return json.loads(fig.to_json())
    
    @staticmethod
    def create_heatmap(df: pd.DataFrame, columns: Optional[List[str]] = None) -> Dict[str, Any]:
        if columns:
            df_subset = df[columns]
        else:
            df_subset = df.select_dtypes(include=[np.number])
        
        corr_matrix = df_subset.corr()
        
        fig = go.Figure(data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale='RdBu',
            zmid=0,
            text=np.round(corr_matrix.values, 2),
            texttemplate='%{text}',
            textfont={'size': 10}
        ))
        
        fig.update_layout(
            title='Correlation Heatmap',
            height=500,
            width=500
        )
        
        return json.loads(fig.to_json())
    
    @staticmethod
    def create_pie_chart(df: pd.DataFrame, values_col: str,
                        names_col: str) -> Dict[str, Any]:
        fig = go.Figure(data=[go.Pie(
            labels=df[names_col],
            values=df[values_col],
            hole=0.3
        )])
        
        fig.update_layout(
            title=f'Distribution of {values_col} by {names_col}',
            height=400
        )
        
        return json.loads(fig.to_json())
    
    @staticmethod
    def create_3d_scatter(df: pd.DataFrame, x_col: str, y_col: str,
                         z_col: str, color_col: Optional[str] = None) -> Dict[str, Any]:
        fig = go.Figure(data=[go.Scatter3d(
            x=df[x_col],
            y=df[y_col],
            z=df[z_col],
            mode='markers',
            marker=dict(
                size=5,
                color=df[color_col] if color_col else df[z_col],
                colorscale='Viridis',
                showscale=True
            )
        )])
        
        fig.update_layout(
            title='3D Scatter Plot',
            scene=dict(
                xaxis_title=x_col,
                yaxis_title=y_col,
                zaxis_title=z_col
            ),
            height=500
        )
        
        return json.loads(fig.to_json())
    
    @staticmethod
    def create_violin_plot(df: pd.DataFrame, column: str,
                          group_by: Optional[str] = None) -> Dict[str, Any]:
        if group_by:
            fig = px.violin(df, y=column, x=group_by, box=True, points='all')
        else:
            fig = px.violin(df, y=column, box=True, points='all')
        
        fig.update_layout(
            title=f'Violin Plot of {column}',
            height=400
        )
        
        return json.loads(fig.to_json())