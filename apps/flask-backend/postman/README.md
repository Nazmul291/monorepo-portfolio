# Postman Collection Guide

## 📥 Import Instructions

1. Open Postman
2. Click "Import" button
3. Select `Flask_Analytics_API.postman_collection.json`
4. The collection will be added to your workspace

## 🚀 Quick Start

1. **Start the Flask server:**
   ```bash
   python src/app.py
   ```

2. **Set base URL:**
   - Default: `http://localhost:5000`
   - Update the `baseUrl` variable if using different host/port

3. **Upload a dataset first:**
   - Use "Dataset Management > Upload Dataset"
   - Select one of the sample CSV files from `data/` folder
   - The dataset ID will be automatically saved as a variable

## 📁 Collection Structure

### 1. **Health & Basic** (4 endpoints)
- Health Check - Service status
- Hello - Simple greeting endpoint
- Get Users - List sample users
- Create User - Add new user

### 2. **Dataset Management** (4 endpoints)
- Upload Dataset - Supports CSV, JSON, Excel, Parquet
- List All Datasets - View all uploaded datasets
- Preview Dataset - View first N rows
- Delete Dataset - Remove dataset from memory

### 3. **Statistical Analysis** (5 endpoints)
- Descriptive Statistics - Mean, median, outliers
- Correlation Analysis - Pearson, Spearman, Kendall
- Linear Regression - R², coefficients
- K-Means Clustering - Customer segmentation
- PCA Analysis - Dimensionality reduction

### 4. **Visualizations** (9 endpoints)
- Histogram - Distribution plots
- Scatter Plot - 2D relationships
- Line Chart - Time series
- Bar Chart - Categorical comparisons
- Box Plot - Quartiles & outliers
- Heatmap - Correlation matrix
- Pie Chart - Proportions
- 3D Scatter - Multi-dimensional data
- Violin Plot - Distribution shape

### 5. **Data Processing** (1 endpoint)
- Process Data - Clean, filter, aggregate operations

### 6. **Export** (3 endpoints)
- Export as CSV
- Export as JSON
- Export as Excel

### 7. **Cache Management** (2 endpoints)
- Get Cache Statistics
- Clear Cache

## 🔑 Variables

The collection uses these variables:
- `baseUrl`: API base URL (default: `http://localhost:5000`)
- `datasetId`: Automatically set after uploading a dataset

## 🧪 Test Scripts

The collection includes automatic test scripts that:
- Save dataset IDs after upload
- Log response times
- Check for errors
- Update variables for chained requests

## 📊 Sample Workflows

### Basic Analysis Workflow:
1. Upload Dataset → Auto-saves dataset ID
2. Preview Dataset → View data structure
3. Descriptive Statistics → Get summary stats
4. Create Visualization → Generate charts
5. Export Results → Download processed data

### Data Processing Pipeline:
1. Upload raw data
2. Process Data (clean, filter, aggregate)
3. Analyze processed dataset
4. Export cleaned data

### Machine Learning Workflow:
1. Upload customer data
2. Run K-Means Clustering
3. Analyze segments
4. Create visualizations
5. Export segments

## 💡 Tips

1. **Dataset ID Management:**
   - The collection automatically captures and uses dataset IDs
   - Check the console for saved IDs

2. **File Uploads:**
   - Update file paths in form-data to your local files
   - Maximum file size: 100MB

3. **Visualization Results:**
   - Returns Plotly JSON format
   - Can be rendered in any Plotly-compatible viewer

4. **Caching:**
   - Preview endpoints are cached for 5 minutes
   - Use cache/clear to reset

5. **Error Handling:**
   - All errors return structured JSON
   - Check response codes and error messages

## 🔍 Example Requests

### Upload CSV:
```
POST /api/analytics/upload
Form-data: file = sales_data.csv
```

### Get Statistics:
```json
POST /api/analytics/datasets/{id}/statistics
{
  "columns": ["total_sales", "quantity"]
}
```

### Create Scatter Plot:
```json
POST /api/analytics/datasets/{id}/visualize
{
  "type": "scatter",
  "config": {
    "x_col": "price",
    "y_col": "sales",
    "color_col": "category"
  }
}
```

### Filter & Aggregate:
```json
POST /api/analytics/datasets/{id}/process
{
  "operations": [
    {
      "type": "filter",
      "filters": [
        {"column": "sales", "operator": "gt", "value": 1000}
      ]
    },
    {
      "type": "aggregate",
      "group_by": ["region"],
      "aggregations": {
        "sales": ["sum", "mean"]
      }
    }
  ]
}
```

## 📝 Notes

- All POST endpoints accept JSON payloads
- File uploads use multipart/form-data
- Responses are in JSON format
- Export endpoints return files or JSON
- Dataset IDs are UUIDs
- Processing creates new datasets (non-destructive)