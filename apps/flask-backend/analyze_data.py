#!/usr/bin/env python3
"""
Analyze the downloaded datasets using our data analysis module
"""

import pandas as pd
import numpy as np
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.services.data_processor import DataProcessor
from src.services.statistical_analysis import StatisticalAnalysis
from src.utils.data_helpers import DataHelpers
from src.analytics.visualization import VisualizationService
import json

def analyze_sales_data():
    """Perform comprehensive analysis on sales data"""
    print("\n" + "="*60)
    print("📊 SALES DATA ANALYSIS")
    print("="*60)
    
    # Load the data
    df = pd.read_csv('data/sales_data.csv')
    df['date'] = pd.to_datetime(df['date'])
    
    print(f"\n📈 Dataset Shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"📅 Date Range: {df['date'].min().date()} to {df['date'].max().date()}")
    
    # 1. Data Summary
    print("\n📋 Data Summary:")
    print("-" * 40)
    summary = DataHelpers.generate_summary_report(df)
    print(f"Memory Usage: {summary['memory_usage']:.2f} MB")
    print(f"Duplicate Rows: {summary['duplicates']}")
    print(f"Missing Data Points: {summary['missing_data']['total_missing']}")
    
    # 2. Descriptive Statistics
    print("\n📊 Key Metrics:")
    print("-" * 40)
    stats = StatisticalAnalysis.descriptive_statistics(df, ['total_sales', 'quantity', 'unit_price', 'discount_percent'])
    
    for metric in ['total_sales', 'quantity', 'unit_price']:
        if metric in stats['summary']:
            print(f"\n{metric.replace('_', ' ').title()}:")
            print(f"  Mean: ${stats['summary'][metric]['mean']:.2f}" if 'price' in metric or 'sales' in metric else f"  Mean: {stats['summary'][metric]['mean']:.2f}")
            print(f"  Median: ${stats['summary'][metric]['50%']:.2f}" if 'price' in metric or 'sales' in metric else f"  Median: {stats['summary'][metric]['50%']:.2f}")
            print(f"  Std Dev: ${stats['summary'][metric]['std']:.2f}" if 'price' in metric or 'sales' in metric else f"  Std Dev: {stats['summary'][metric]['std']:.2f}")
    
    # 3. Sales by Category
    print("\n🛍️ Sales by Category:")
    print("-" * 40)
    category_sales = df.groupby('category')['total_sales'].agg(['sum', 'mean', 'count'])
    category_sales = category_sales.sort_values('sum', ascending=False)
    for category, row in category_sales.iterrows():
        print(f"{category:15} Total: ${row['sum']:,.2f} | Avg: ${row['mean']:,.2f} | Count: {row['count']:.0f}")
    
    # 4. Sales by Region
    print("\n🌍 Sales by Region:")
    print("-" * 40)
    region_sales = df.groupby('region')['total_sales'].agg(['sum', 'mean', 'count'])
    region_sales = region_sales.sort_values('sum', ascending=False)
    for region, row in region_sales.iterrows():
        print(f"{region:10} Total: ${row['sum']:,.2f} | Avg: ${row['mean']:,.2f} | Count: {row['count']:.0f}")
    
    # 5. Top Products
    print("\n🏆 Top 5 Products by Revenue:")
    print("-" * 40)
    product_sales = df.groupby('product_name')['total_sales'].sum().sort_values(ascending=False)
    for i, (product, sales) in enumerate(product_sales.head().items(), 1):
        print(f"{i}. {product:15} ${sales:,.2f}")
    
    # 6. Correlation Analysis
    print("\n🔗 Correlation Analysis:")
    print("-" * 40)
    numeric_cols = ['quantity', 'unit_price', 'discount_percent', 'customer_satisfaction', 'total_sales']
    corr_result = StatisticalAnalysis.correlation_analysis(df[numeric_cols].dropna(), threshold=0.3)
    
    if corr_result['strong_correlations']:
        print("Strong correlations found:")
        for corr in corr_result['strong_correlations'][:5]:
            print(f"  {corr['variable1']} ↔ {corr['variable2']}: {corr['correlation']:.3f} ({corr['strength']})")
    
    # 7. Return Rate Analysis
    print("\n📦 Return Rate Analysis:")
    print("-" * 40)
    return_rate = df['return_status'].mean() * 100
    returns_by_channel = df.groupby('sales_channel')['return_status'].mean() * 100
    print(f"Overall Return Rate: {return_rate:.1f}%")
    print("\nReturn Rate by Channel:")
    for channel, rate in returns_by_channel.items():
        print(f"  {channel:10} {rate:.1f}%")
    
    return df

def analyze_customer_data():
    """Analyze customer segmentation data"""
    print("\n" + "="*60)
    print("👥 CUSTOMER DATA ANALYSIS")
    print("="*60)
    
    df = pd.read_csv('data/customer_data.csv')
    
    print(f"\n📈 Dataset Shape: {df.shape[0]} rows × {df.shape[1]} columns")
    
    # 1. Customer Demographics
    print("\n👤 Customer Demographics:")
    print("-" * 40)
    print(f"Age Range: {df['age'].min()} - {df['age'].max()} years")
    print(f"Average Age: {df['age'].mean():.1f} years")
    print(f"\nGender Distribution:")
    gender_dist = df['gender'].value_counts()
    for gender, count in gender_dist.items():
        print(f"  {gender:6} {count:3d} ({count/len(df)*100:.1f}%)")
    
    # 2. Income Analysis
    print("\n💰 Income Analysis:")
    print("-" * 40)
    print(f"Median Income: ${df['income'].median():,.2f}")
    print(f"Mean Income: ${df['income'].mean():,.2f}")
    print(f"Income Range: ${df['income'].min():,.2f} - ${df['income'].max():,.2f}")
    
    # 3. Customer Segmentation (K-Means)
    print("\n🎯 Customer Segmentation (K-Means Clustering):")
    print("-" * 40)
    features = ['age', 'income', 'spending_score', 'total_purchases']
    cluster_result = StatisticalAnalysis.clustering_analysis(df, features, n_clusters=4)
    
    print(f"Number of Clusters: {cluster_result['n_clusters']}")
    print(f"Inertia Score: {cluster_result['inertia']:.2f}")
    print("\nCluster Distribution:")
    for cluster in cluster_result['cluster_stats']:
        print(f"  Cluster {cluster['cluster_id']}: {cluster['size']} customers ({cluster['percentage']:.1f}%)")
    
    # 4. Loyalty Tier Analysis
    print("\n🏅 Loyalty Tier Distribution:")
    print("-" * 40)
    loyalty_stats = df.groupby('loyalty_tier').agg({
        'customer_lifetime_value': ['mean', 'sum'],
        'customer_id': 'count'
    })
    
    tiers = ['Bronze', 'Silver', 'Gold', 'Platinum']
    for tier in tiers:
        if tier in loyalty_stats.index:
            count = loyalty_stats.loc[tier, ('customer_id', 'count')]
            avg_clv = loyalty_stats.loc[tier, ('customer_lifetime_value', 'mean')]
            total_clv = loyalty_stats.loc[tier, ('customer_lifetime_value', 'sum')]
            print(f"{tier:10} {count:3.0f} customers | Avg CLV: ${avg_clv:,.2f} | Total: ${total_clv:,.2f}")
    
    # 5. Spending Patterns
    print("\n💳 Spending Patterns:")
    print("-" * 40)
    print(f"Average Spending Score: {df['spending_score'].mean():.1f}/100")
    print(f"Average Transaction Value: ${df['avg_transaction_value'].mean():.2f}")
    print(f"Average Total Purchases: {df['total_purchases'].mean():.1f}")
    
    # High-value customers
    high_value = df[df['customer_lifetime_value'] > df['customer_lifetime_value'].quantile(0.9)]
    print(f"\n🌟 High-Value Customers (Top 10%): {len(high_value)} customers")
    print(f"  Their avg CLV: ${high_value['customer_lifetime_value'].mean():,.2f}")
    
    return df

def analyze_iris_data():
    """Analyze Iris dataset for classification"""
    print("\n" + "="*60)
    print("🌺 IRIS DATASET ANALYSIS")
    print("="*60)
    
    df = pd.read_csv('data/iris_data.csv')
    
    print(f"\n📈 Dataset Shape: {df.shape[0]} rows × {df.shape[1]} columns")
    
    # 1. Species Distribution
    print("\n🌸 Species Distribution:")
    print("-" * 40)
    species_count = df['species_name'].value_counts()
    for species, count in species_count.items():
        print(f"  {species:12} {count:3d} samples ({count/len(df)*100:.1f}%)")
    
    # 2. Feature Statistics by Species
    print("\n📏 Feature Statistics by Species:")
    print("-" * 40)
    features = ['sepal length (cm)', 'sepal width (cm)', 'petal length (cm)', 'petal width (cm)']
    
    for species in df['species_name'].unique():
        species_df = df[df['species_name'] == species]
        print(f"\n{species.capitalize()}:")
        for feature in features:
            mean_val = species_df[feature].mean()
            std_val = species_df[feature].std()
            print(f"  {feature:20} Mean: {mean_val:.2f} ± {std_val:.2f}")
    
    # 3. PCA Analysis
    print("\n🔬 PCA Analysis:")
    print("-" * 40)
    pca_result = StatisticalAnalysis.pca_analysis(df, features, n_components=2)
    
    print(f"Total Explained Variance (2 components): {pca_result['total_explained_variance']:.1%}")
    for comp in pca_result['components'][:2]:
        print(f"  {comp['component']}: {comp['explained_variance_ratio']:.1%} variance")
    
    # 4. Feature Correlations
    print("\n🔗 Feature Correlations:")
    print("-" * 40)
    corr_result = StatisticalAnalysis.correlation_analysis(df[features], threshold=0.5)
    
    for corr in corr_result['strong_correlations']:
        print(f"  {corr['variable1'][:15]:15} ↔ {corr['variable2'][:15]:15}: {corr['correlation']:.3f}")
    
    # 5. Outlier Detection
    print("\n⚠️ Outlier Detection (IQR method):")
    print("-" * 40)
    for feature in features:
        outliers = DataHelpers.detect_outliers_iqr(df[feature])
        outlier_count = outliers.sum()
        if outlier_count > 0:
            print(f"  {feature:20} {outlier_count} outliers ({outlier_count/len(df)*100:.1f}%)")
    
    return df

def create_sample_visualizations():
    """Generate sample visualization configs"""
    print("\n" + "="*60)
    print("📊 SAMPLE VISUALIZATION CONFIGS")
    print("="*60)
    
    viz_examples = {
        "histogram": {
            "type": "histogram",
            "config": {
                "column": "total_sales",
                "bins": 30
            },
            "description": "Distribution of total sales"
        },
        "scatter": {
            "type": "scatter",
            "config": {
                "x_col": "unit_price",
                "y_col": "total_sales",
                "color_col": "category"
            },
            "description": "Price vs Sales by Category"
        },
        "box": {
            "type": "box",
            "config": {
                "columns": ["spending_score", "age"],
                "group_by": "gender"
            },
            "description": "Customer metrics by gender"
        },
        "heatmap": {
            "type": "heatmap",
            "config": {
                "columns": ["sepal length (cm)", "sepal width (cm)", "petal length (cm)", "petal width (cm)"]
            },
            "description": "Iris feature correlations"
        }
    }
    
    print("\n📈 Visualization examples for API testing:")
    print("-" * 40)
    for name, viz in viz_examples.items():
        print(f"\n{name.upper()} - {viz['description']}:")
        print(f"POST /api/analytics/datasets/<dataset_id>/visualize")
        print(json.dumps(viz, indent=2))
    
    return viz_examples

def main():
    """Run all analyses"""
    print("\n" + "="*60)
    print("🚀 RUNNING COMPREHENSIVE DATA ANALYSIS")
    print("="*60)
    
    # Analyze all datasets
    sales_df = analyze_sales_data()
    customer_df = analyze_customer_data()
    iris_df = analyze_iris_data()
    
    # Show visualization configs
    viz_configs = create_sample_visualizations()
    
    # Summary
    print("\n" + "="*60)
    print("✅ ANALYSIS COMPLETE")
    print("="*60)
    print("\n📊 Datasets analyzed:")
    print("  1. Sales Data - Business transactions analysis")
    print("  2. Customer Data - Segmentation and CLV analysis")
    print("  3. Iris Data - Classification dataset analysis")
    print("\n💡 To use these with the Flask API:")
    print("  1. Start the Flask server: python src/app.py")
    print("  2. Upload datasets via POST /api/analytics/upload")
    print("  3. Use the dataset IDs for analysis endpoints")
    print("\n📁 Data files saved in: ./data/")

if __name__ == "__main__":
    main()