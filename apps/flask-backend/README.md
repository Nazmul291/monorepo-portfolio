# Flask Analytics Backend

A comprehensive Flask-based data analysis API with statistical analysis, visualization, and data processing capabilities.

## 🚀 Features

### Core Capabilities
- **Data Processing**: Upload and process CSV, JSON, Excel, and Parquet files
- **Statistical Analysis**: Descriptive statistics, correlations, regression, clustering, PCA
- **Visualizations**: 9 chart types using Plotly (histogram, scatter, heatmap, 3D plots, etc.)
- **Data Transformation**: Clean, filter, aggregate, and normalize datasets
- **Export Options**: Download processed data as CSV, JSON, or Excel
- **Performance**: Built-in caching, error handling, and validation middleware

### Technical Features
- RESTful API with 30+ endpoints
- CORS support for cross-origin requests
- LRU caching with TTL for performance
- Comprehensive error handling
- Request validation middleware
- Organized modular architecture

## 📁 Project Structure

```
flask-backend/
├── src/
│   ├── analytics/          # Analytics endpoints and visualization
│   ├── config/            # Configuration settings
│   ├── middleware/        # Validation, caching, error handling
│   ├── models/            # Data models and schemas
│   ├── services/          # Business logic (processing, statistics)
│   ├── utils/             # Helper functions
│   └── app.py            # Main Flask application
├── data/                  # Sample datasets
├── postman/              # Postman collection and docs
├── requirements.txt      # Python dependencies
└── run.sh               # Startup script
```

## 🛠️ Setup

1. **Create a virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Generate sample datasets (optional):**
```bash
python download_dataset.py
```

## 🚀 Running the Application

### Quick Start
```bash
./run.sh
```

### Manual Start
```bash
python src/app.py
```

The server will start on `http://localhost:5000`

## 📊 API Endpoints

### Dataset Management
- `POST /api/analytics/upload` - Upload dataset (CSV, JSON, Excel, Parquet)
- `GET /api/analytics/datasets` - List all datasets
- `GET /api/analytics/datasets/{id}/preview` - Preview dataset
- `DELETE /api/analytics/datasets/{id}` - Delete dataset

### Statistical Analysis
- `POST /api/analytics/datasets/{id}/statistics` - Descriptive statistics
- `POST /api/analytics/datasets/{id}/correlation` - Correlation analysis
- `POST /api/analytics/datasets/{id}/regression` - Linear regression
- `POST /api/analytics/datasets/{id}/clustering` - K-Means clustering
- `POST /api/analytics/datasets/{id}/pca` - PCA analysis

### Visualizations
- `POST /api/analytics/datasets/{id}/visualize` - Create charts (9 types available)

### Data Processing
- `POST /api/analytics/datasets/{id}/process` - Transform data (clean, filter, aggregate)
- `GET /api/analytics/datasets/{id}/export` - Export as CSV/JSON/Excel

### Cache Management
- `GET /api/analytics/cache/stats` - Cache statistics
- `POST /api/analytics/cache/clear` - Clear cache

## 🧪 Testing with Postman

1. **Import the collection:**
   - Open Postman
   - Import `postman/Flask_Analytics_API.postman_collection.json`

2. **Test workflow:**
   - Upload a dataset from `data/` folder
   - Dataset ID auto-saves as variable
   - Use any analysis endpoint
   - Export results

See `postman/README.md` for detailed Postman usage.

## 📈 Sample Datasets

Three sample datasets are included in `data/`:
- `sales_data.csv` - 1000 sales transactions
- `customer_data.csv` - 500 customer records
- `iris_data.csv` - 150 iris flower samples

## 🔧 Configuration

Edit `src/config/config.py` to customize:
- Maximum file size (default: 100MB)
- Allowed file types
- Cache TTL (default: 1 hour)
- Database settings

## 📝 Examples

### Upload and Analyze Dataset
```python
# 1. Upload CSV
POST /api/analytics/upload
Form-data: file = sales_data.csv

# 2. Get Statistics
POST /api/analytics/datasets/{id}/statistics
{
  "columns": ["total_sales", "quantity"]
}

# 3. Create Visualization
POST /api/analytics/datasets/{id}/visualize
{
  "type": "scatter",
  "config": {
    "x_col": "price",
    "y_col": "sales"
  }
}
```

## 🚦 Health Check

```bash
curl http://localhost:5000/api/health
```

## 📚 Documentation

- API Documentation: See Postman collection
- Code Documentation: Inline docstrings
- Architecture: See README_ANALYTICS.md

## 🤝 Contributing

1. Follow the existing code structure
2. Add tests for new features
3. Update Postman collection for new endpoints
4. Document changes in README

## 📄 License

MIT