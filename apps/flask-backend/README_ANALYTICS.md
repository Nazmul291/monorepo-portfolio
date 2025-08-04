# Data Analysis Module

## Overview
A comprehensive data analysis module for Flask backend with statistical analysis, visualization, and data processing capabilities.

## Features

### Data Processing
- File upload support (CSV, JSON, Excel, Parquet)
- Data cleaning and transformation
- Filtering and aggregation
- Outlier detection
- Missing data handling

### Statistical Analysis
- Descriptive statistics
- Correlation analysis (Pearson, Spearman, Kendall)
- Linear regression
- Clustering (K-Means)
- Principal Component Analysis (PCA)
- Time series decomposition

### Visualization
- Histogram, Scatter plots, Line charts
- Bar charts, Box plots, Heatmaps
- Pie charts, 3D scatter plots, Violin plots

### Middleware
- Request validation
- Response caching
- Error handling
- File upload validation

## API Endpoints

### Dataset Management
- `POST /api/analytics/upload` - Upload dataset
- `GET /api/analytics/datasets` - List all datasets
- `GET /api/analytics/datasets/<id>/preview` - Preview dataset
- `DELETE /api/analytics/datasets/<id>` - Delete dataset
- `GET /api/analytics/datasets/<id>/export` - Export dataset (CSV/JSON/Excel)

### Analysis
- `POST /api/analytics/datasets/<id>/statistics` - Get descriptive statistics
- `POST /api/analytics/datasets/<id>/correlation` - Correlation analysis
- `POST /api/analytics/datasets/<id>/regression` - Linear regression
- `POST /api/analytics/datasets/<id>/clustering` - K-Means clustering
- `POST /api/analytics/datasets/<id>/pca` - PCA analysis

### Visualization
- `POST /api/analytics/datasets/<id>/visualize` - Create visualizations

### Data Processing
- `POST /api/analytics/datasets/<id>/process` - Apply data transformations

## Project Structure
```
src/
├── analytics/
│   ├── routes.py          # API endpoints
│   └── visualization.py   # Visualization services
├── config/
│   └── config.py          # Configuration settings
├── middleware/
│   ├── cache.py           # Caching middleware
│   ├── error_handler.py  # Error handling
│   └── validation.py     # Request validation
├── models/
│   └── data_models.py    # Data models and schemas
├── services/
│   ├── data_processor.py # Data processing logic
│   └── statistical_analysis.py # Statistical analysis
└── utils/
    └── data_helpers.py    # Helper functions
```

## Installation
```bash
pip install -r requirements.txt
```

## Usage Example
```python
# Upload dataset
POST /api/analytics/upload
Form-data: file=data.csv

# Get statistics
POST /api/analytics/datasets/<id>/statistics
{
    "columns": ["column1", "column2"]
}

# Create visualization
POST /api/analytics/datasets/<id>/visualize
{
    "type": "scatter",
    "config": {
        "x_col": "column1",
        "y_col": "column2"
    }
}
```