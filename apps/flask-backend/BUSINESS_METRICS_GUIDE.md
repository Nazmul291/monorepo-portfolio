# Business Metrics API Guide

## Available Business Metrics Endpoints

Your Flask analytics API now includes powerful business metrics calculations:

### 1. **Conversion Rate** (`/api/analytics/datasets/{id}/conversion`)
Calculate conversion rates for any action/event in your data.

**Example Request:**
```json
POST /api/analytics/datasets/{id}/conversion
{
  "action_column": "email_subscribed",
  "group_by": ["loyalty_tier"]
}
```

**Response includes:**
- Overall conversion rate (70.2% for email subscriptions)
- Segmented rates by loyalty tier
- Lift vs overall for each segment
- Bronze tier has highest conversion (75%)
- Platinum tier has lowest (61.36%)

### 2. **Lifetime Value (LTV)** (`/api/analytics/datasets/{id}/ltv`)
Analyze customer lifetime value distributions and segments.

**Example Request:**
```json
POST /api/analytics/datasets/{id}/ltv
{
  "revenue_column": "customer_lifetime_value",
  "user_column": "customer_id"
}
```

**Response includes:**
- Average LTV: $13,711.72
- LTV segments (Low to VIP)
- VIP segment (top 10%): avg $37,259.63
- Revenue contribution by segment
- Percentile distribution

### 3. **Churn Analysis** (`/api/analytics/datasets/{id}/churn`)
Calculate churn and retention rates.

**Example Request:**
```json
POST /api/analytics/datasets/{id}/churn
{
  "active_column": "email_subscribed",
  "date_column": "last_purchase_date",
  "user_column": "customer_id"
}
```

**Response includes:**
- Churn rate: 29.8%
- Retention rate: 70.2%
- Active vs churned users
- Churn risk distribution (if date provided)

### 4. **Funnel Analysis** (`/api/analytics/datasets/{id}/funnel`)
Track conversion through multi-step processes.

**Example Request:**
```json
POST /api/analytics/datasets/{id}/funnel
{
  "funnel_stages": ["visited", "signed_up", "purchased", "returned"],
  "user_id_column": "customer_id"
}
```

**Response includes:**
- Conversion at each stage
- Drop-off rates between stages
- Biggest drop-off point
- Overall funnel conversion

## Common Use Cases

### E-commerce Conversion Analysis
```python
# 1. Upload sales data
POST /api/analytics/upload
Form-data: file = sales_data.csv

# 2. Calculate purchase conversion by channel
POST /api/analytics/datasets/{id}/conversion
{
  "action_column": "purchased",
  "group_by": ["sales_channel", "region"]
}

# 3. Analyze customer LTV
POST /api/analytics/datasets/{id}/ltv
{
  "revenue_column": "total_sales",
  "user_column": "customer_id",
  "cost_column": "acquisition_cost"
}
```

### SaaS Metrics Analysis
```python
# Calculate trial-to-paid conversion
POST /api/analytics/datasets/{id}/conversion
{
  "action_column": "converted_to_paid",
  "group_by": ["plan_type", "source"]
}

# Analyze churn by cohort
POST /api/analytics/datasets/{id}/churn
{
  "active_column": "is_active",
  "date_column": "last_login",
  "user_column": "user_id"
}
```

### Marketing Campaign Analysis
```python
# Email campaign conversion
POST /api/analytics/datasets/{id}/conversion
{
  "action_column": "clicked",
  "total_column": "emails_sent",
  "group_by": ["campaign_type"]
}

# Lead funnel analysis
POST /api/analytics/datasets/{id}/funnel
{
  "funnel_stages": ["lead", "mql", "sql", "opportunity", "customer"],
  "user_id_column": "lead_id"
}
```

## Advanced Features

### Segmented Conversion with Lift Analysis
The conversion endpoint automatically calculates lift vs overall for each segment:
- **Positive lift**: Segment performs better than average
- **Negative lift**: Segment underperforms
- Use for A/B testing and optimization

### LTV Segmentation
Automatically segments customers into 5 tiers:
- **VIP** (top 10%): Focus retention efforts
- **High** (75-90%): Upsell opportunities
- **Average** (50-75%): Standard engagement
- **Below Average** (25-50%): Re-engagement campaigns
- **Low** (bottom 25%): Cost optimization

### Churn Risk Categories
When date column provided, categorizes users:
- **Active**: < 30 days since last activity
- **At Risk**: 30-60 days
- **High Risk**: 60-90 days
- **Churned**: > 90 days

## Response Examples

### Conversion Rate Response
```json
{
  "overall": {
    "conversion_rate": 70.2,
    "total_attempts": 500,
    "successful_conversions": 351
  },
  "segments": [
    {
      "segment": "Bronze",
      "conversion_rate": 75.0,
      "lift_vs_overall": 6.84
    }
  ]
}
```

### LTV Response
```json
{
  "overall": {
    "avg_ltv": 13711.72,
    "median_ltv": 10597.06
  },
  "segments": [
    {
      "segment": "VIP",
      "user_count": 50,
      "avg_ltv": 37259.63,
      "revenue_contribution": 27.17
    }
  ]
}
```

## Tips for Best Results

1. **Data Preparation**
   - Ensure boolean columns for conversion analysis
   - Include user IDs for cohort analysis
   - Add timestamps for time-based metrics

2. **Segmentation**
   - Use `group_by` to find high-performing segments
   - Compare lift values to identify opportunities
   - Focus on segments with highest potential

3. **Optimization**
   - Monitor conversion trends over time
   - Track LTV by acquisition channel
   - Identify early churn indicators

4. **Integration**
   - Combine with visualization endpoints for dashboards
   - Export results for further analysis
   - Schedule regular metric updates