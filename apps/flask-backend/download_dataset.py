#!/usr/bin/env python3
"""
Download and prepare sample datasets for analysis
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json

def create_sales_dataset():
    """Create a synthetic sales dataset for analysis"""
    np.random.seed(42)
    
    # Generate date range
    start_date = datetime(2023, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(365)]
    
    # Generate sales data
    n_records = 1000
    
    data = {
        'date': np.random.choice(dates, n_records),
        'product_id': np.random.choice(['P001', 'P002', 'P003', 'P004', 'P005'], n_records),
        'product_name': np.random.choice(['Laptop', 'Phone', 'Tablet', 'Monitor', 'Keyboard'], n_records),
        'category': np.random.choice(['Electronics', 'Accessories', 'Computing'], n_records),
        'quantity': np.random.randint(1, 20, n_records),
        'unit_price': np.random.uniform(50, 2000, n_records),
        'customer_id': np.random.randint(1000, 2000, n_records),
        'region': np.random.choice(['North', 'South', 'East', 'West'], n_records),
        'sales_channel': np.random.choice(['Online', 'Store', 'Partner'], n_records),
        'discount_percent': np.random.uniform(0, 30, n_records),
        'customer_satisfaction': np.random.uniform(1, 5, n_records),
        'return_status': np.random.choice([0, 1], n_records, p=[0.9, 0.1])
    }
    
    df = pd.DataFrame(data)
    
    # Calculate total sales
    df['total_sales'] = df['quantity'] * df['unit_price'] * (1 - df['discount_percent']/100)
    
    # Add some missing values for testing
    df.loc[np.random.choice(df.index, 50, replace=False), 'customer_satisfaction'] = np.nan
    
    # Sort by date
    df = df.sort_values('date')
    
    return df

def create_customer_dataset():
    """Create a synthetic customer dataset"""
    np.random.seed(42)
    
    n_customers = 500
    
    data = {
        'customer_id': range(1000, 1000 + n_customers),
        'age': np.random.randint(18, 80, n_customers),
        'gender': np.random.choice(['M', 'F', 'Other'], n_customers, p=[0.45, 0.45, 0.1]),
        'income': np.random.lognormal(10.5, 0.5, n_customers),
        'spending_score': np.random.randint(1, 100, n_customers),
        'membership_years': np.random.uniform(0, 10, n_customers),
        'total_purchases': np.random.randint(1, 100, n_customers),
        'avg_transaction_value': np.random.uniform(50, 500, n_customers),
        'preferred_category': np.random.choice(['Electronics', 'Clothing', 'Food', 'Books'], n_customers),
        'email_subscribed': np.random.choice([True, False], n_customers, p=[0.7, 0.3]),
        'loyalty_tier': np.random.choice(['Bronze', 'Silver', 'Gold', 'Platinum'], n_customers, p=[0.4, 0.3, 0.2, 0.1])
    }
    
    df = pd.DataFrame(data)
    
    # Add customer lifetime value
    df['customer_lifetime_value'] = df['total_purchases'] * df['avg_transaction_value']
    
    return df

def download_iris_dataset():
    """Download the classic Iris dataset"""
    from sklearn.datasets import load_iris
    
    iris = load_iris()
    df = pd.DataFrame(iris.data, columns=iris.feature_names)
    df['species'] = iris.target
    df['species_name'] = df['species'].map({0: 'setosa', 1: 'versicolor', 2: 'virginica'})
    
    return df

def main():
    """Generate and save all datasets"""
    
    print("Creating sample datasets...")
    
    # Create sales dataset
    sales_df = create_sales_dataset()
    sales_df.to_csv('data/sales_data.csv', index=False)
    print(f"✓ Sales dataset created: {sales_df.shape[0]} rows, {sales_df.shape[1]} columns")
    
    # Create customer dataset
    customer_df = create_customer_dataset()
    customer_df.to_csv('data/customer_data.csv', index=False)
    print(f"✓ Customer dataset created: {customer_df.shape[0]} rows, {customer_df.shape[1]} columns")
    
    # Download Iris dataset
    iris_df = download_iris_dataset()
    iris_df.to_csv('data/iris_data.csv', index=False)
    print(f"✓ Iris dataset downloaded: {iris_df.shape[0]} rows, {iris_df.shape[1]} columns")
    
    # Create a summary
    summary = {
        'datasets': {
            'sales_data.csv': {
                'rows': sales_df.shape[0],
                'columns': sales_df.shape[1],
                'description': 'Synthetic sales transactions data with products, customers, and regions'
            },
            'customer_data.csv': {
                'rows': customer_df.shape[0],
                'columns': customer_df.shape[1],
                'description': 'Customer demographics and behavior data'
            },
            'iris_data.csv': {
                'rows': iris_df.shape[0],
                'columns': iris_df.shape[1],
                'description': 'Classic Iris flower dataset for classification'
            }
        }
    }
    
    with open('data/datasets_info.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    print("\n📊 All datasets created successfully in the 'data' directory!")
    
    return sales_df, customer_df, iris_df

if __name__ == "__main__":
    main()