import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta, timezone

class BusinessMetrics:
    """Calculate various business metrics including conversion rates"""
    
    @staticmethod
    def calculate_conversion_rate(df: pd.DataFrame, 
                                 action_column: str,
                                 total_column: Optional[str] = None,
                                 group_by: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Calculate conversion rate
        
        Args:
            df: DataFrame with data
            action_column: Column indicating successful action (1/0, True/False, or count)
            total_column: Column for total attempts (if None, uses row count)
            group_by: Columns to group by for segmented conversion rates
        """
        results = {}
        
        # Overall conversion rate
        if total_column:
            total_attempts = df[total_column].sum()
            successful_actions = df[action_column].sum()
        else:
            total_attempts = len(df)
            # Handle boolean or binary columns
            if df[action_column].dtype == 'bool':
                successful_actions = df[action_column].sum()
            else:
                successful_actions = (df[action_column] > 0).sum()
        
        overall_rate = (successful_actions / total_attempts * 100) if total_attempts > 0 else 0
        
        results['overall'] = {
            'conversion_rate': round(overall_rate, 2),
            'total_attempts': int(total_attempts),
            'successful_conversions': int(successful_actions),
            'failed_conversions': int(total_attempts - successful_actions)
        }
        
        # Segmented conversion rates
        if group_by:
            segments = []
            for name, group in df.groupby(group_by):
                if total_column:
                    group_total = group[total_column].sum()
                    group_success = group[action_column].sum()
                else:
                    group_total = len(group)
                    if group[action_column].dtype == 'bool':
                        group_success = group[action_column].sum()
                    else:
                        group_success = (group[action_column] > 0).sum()
                
                rate = (group_success / group_total * 100) if group_total > 0 else 0
                
                segment_data = {
                    'segment': name if isinstance(name, str) else str(name),
                    'conversion_rate': round(rate, 2),
                    'total_attempts': int(group_total),
                    'successful_conversions': int(group_success)
                }
                
                # Add segment identifiers
                if isinstance(name, tuple):
                    for i, col in enumerate(group_by):
                        segment_data[col] = name[i]
                else:
                    segment_data[group_by[0]] = name
                
                segments.append(segment_data)
            
            # Sort by conversion rate
            segments.sort(key=lambda x: x['conversion_rate'], reverse=True)
            results['segments'] = segments
            
            # Calculate lift for each segment vs overall
            for segment in segments:
                segment['lift_vs_overall'] = round(
                    (segment['conversion_rate'] - overall_rate) / overall_rate * 100, 2
                ) if overall_rate > 0 else 0
        
        return results
    
    @staticmethod
    def calculate_funnel_metrics(df: pd.DataFrame, 
                                funnel_stages: List[str],
                                user_id_column: Optional[str] = None) -> Dict[str, Any]:
        """
        Calculate funnel conversion metrics across stages
        
        Args:
            df: DataFrame with funnel data
            funnel_stages: List of column names representing funnel stages
            user_id_column: Column to identify unique users (optional)
        """
        results = {
            'stages': [],
            'overall_conversion': 0,
            'biggest_drop_off': None
        }
        
        total_users = len(df) if not user_id_column else df[user_id_column].nunique()
        previous_count = total_users
        
        for i, stage in enumerate(funnel_stages):
            if stage not in df.columns:
                continue
            
            # Count users who reached this stage
            if df[stage].dtype == 'bool':
                stage_count = df[stage].sum()
            else:
                stage_count = (df[stage] > 0).sum()
            
            # Calculate metrics
            conversion_from_start = (stage_count / total_users * 100) if total_users > 0 else 0
            conversion_from_previous = (stage_count / previous_count * 100) if previous_count > 0 else 0
            drop_off = previous_count - stage_count
            drop_off_rate = (drop_off / previous_count * 100) if previous_count > 0 else 0
            
            stage_metrics = {
                'stage_name': stage,
                'stage_number': i + 1,
                'users_reached': int(stage_count),
                'conversion_from_start': round(conversion_from_start, 2),
                'conversion_from_previous': round(conversion_from_previous, 2),
                'drop_off_count': int(drop_off),
                'drop_off_rate': round(drop_off_rate, 2)
            }
            
            results['stages'].append(stage_metrics)
            
            # Track biggest drop-off
            if i > 0 and (results['biggest_drop_off'] is None or 
                         drop_off_rate > results['biggest_drop_off']['drop_off_rate']):
                results['biggest_drop_off'] = {
                    'from_stage': funnel_stages[i-1],
                    'to_stage': stage,
                    'drop_off_rate': round(drop_off_rate, 2)
                }
            
            previous_count = stage_count
        
        # Overall funnel conversion
        if results['stages']:
            last_stage = results['stages'][-1]
            results['overall_conversion'] = last_stage['conversion_from_start']
        
        return results
    
    @staticmethod
    def calculate_retention_metrics(df: pd.DataFrame,
                                   date_column: str,
                                   user_column: str,
                                   cohort_column: Optional[str] = None,
                                   periods: int = 12) -> Dict[str, Any]:
        """
        Calculate retention metrics and cohort analysis
        """
        df[date_column] = pd.to_datetime(df[date_column])
        
        # Get first purchase date for each user
        first_purchase = df.groupby(user_column)[date_column].min().reset_index()
        first_purchase.columns = [user_column, 'cohort_date']
        
        # Merge with original data
        df_cohort = df.merge(first_purchase, on=user_column)
        
        # Calculate months since first purchase
        df_cohort['months_since_first'] = (
            (df_cohort[date_column] - df_cohort['cohort_date']).dt.days // 30
        )
        
        # Create cohort period
        df_cohort['cohort_month'] = df_cohort['cohort_date'].dt.to_period('M')
        
        # Create retention matrix
        retention_matrix = df_cohort.groupby(['cohort_month', 'months_since_first'])[user_column].nunique().reset_index()
        retention_matrix.columns = ['cohort_month', 'period', 'users']
        
        # Get cohort sizes
        cohort_sizes = df_cohort.groupby('cohort_month')[user_column].nunique().reset_index()
        cohort_sizes.columns = ['cohort_month', 'cohort_size']
        
        # Calculate retention rates
        retention_matrix = retention_matrix.merge(cohort_sizes, on='cohort_month')
        retention_matrix['retention_rate'] = (
            retention_matrix['users'] / retention_matrix['cohort_size'] * 100
        )
        
        # Pivot for matrix view
        retention_pivot = retention_matrix.pivot_table(
            index='cohort_month',
            columns='period',
            values='retention_rate'
        ).fillna(0)
        
        # Calculate average retention by period
        avg_retention = []
        for period in range(min(periods, retention_pivot.shape[1])):
            if period in retention_pivot.columns:
                avg_rate = retention_pivot[period].mean()
                avg_retention.append({
                    'period': period,
                    'avg_retention_rate': round(avg_rate, 2),
                    'description': f'Month {period}' if period > 0 else 'Initial'
                })
        
        return {
            'cohort_retention_matrix': retention_pivot.round(2).to_dict(),
            'average_retention_by_period': avg_retention,
            'cohort_sizes': cohort_sizes.set_index('cohort_month')['cohort_size'].to_dict()
        }
    
    @staticmethod
    def calculate_churn_metrics(df: pd.DataFrame,
                               active_column: str,
                               date_column: Optional[str] = None,
                               user_column: Optional[str] = None) -> Dict[str, Any]:
        """
        Calculate churn rate and related metrics
        """
        results = {}
        
        # Simple churn rate (inactive users / total users)
        total_users = len(df)
        if df[active_column].dtype == 'bool':
            active_users = df[active_column].sum()
        else:
            active_users = (df[active_column] > 0).sum()
        
        churned_users = total_users - active_users
        churn_rate = (churned_users / total_users * 100) if total_users > 0 else 0
        
        results['overall'] = {
            'churn_rate': round(churn_rate, 2),
            'retention_rate': round(100 - churn_rate, 2),
            'total_users': int(total_users),
            'active_users': int(active_users),
            'churned_users': int(churned_users)
        }
        
        # Churn by segments if we have user data
        if user_column and date_column:
            df[date_column] = pd.to_datetime(df[date_column])
            
            # Calculate days since last activity
            last_activity = df.groupby(user_column)[date_column].max().reset_index()
            last_activity['days_since_active'] = (
                datetime.now(timezone.utc) - pd.to_datetime(last_activity[date_column], utc=True)
            ).dt.days
            
            # Categorize churn risk
            conditions = [
                last_activity['days_since_active'] <= 30,
                last_activity['days_since_active'] <= 60,
                last_activity['days_since_active'] <= 90,
                last_activity['days_since_active'] > 90
            ]
            choices = ['Active', 'At Risk', 'High Risk', 'Churned']
            last_activity['churn_status'] = np.select(conditions, choices, default='Unknown')
            
            # Count by status
            churn_distribution = last_activity['churn_status'].value_counts().to_dict()
            
            results['churn_distribution'] = {
                status: {
                    'count': int(count),
                    'percentage': round(count / len(last_activity) * 100, 2)
                }
                for status, count in churn_distribution.items()
            }
            
            results['avg_days_since_active'] = round(last_activity['days_since_active'].mean(), 1)
        
        return results
    
    @staticmethod
    def calculate_ltv_metrics(df: pd.DataFrame,
                            revenue_column: str,
                            user_column: str,
                            date_column: Optional[str] = None,
                            cost_column: Optional[str] = None) -> Dict[str, Any]:
        """
        Calculate Lifetime Value (LTV) metrics
        """
        # Basic LTV calculation
        user_ltv = df.groupby(user_column)[revenue_column].sum().reset_index()
        user_ltv.columns = [user_column, 'ltv']
        
        # If we have cost data, calculate profit
        if cost_column and cost_column in df.columns:
            user_cost = df.groupby(user_column)[cost_column].sum().reset_index()
            user_cost.columns = [user_column, 'total_cost']
            user_ltv = user_ltv.merge(user_cost, on=user_column)
            user_ltv['profit'] = user_ltv['ltv'] - user_ltv['total_cost']
            user_ltv['roi'] = (user_ltv['profit'] / user_ltv['total_cost'] * 100).fillna(0)
        
        # Calculate LTV segments
        ltv_percentiles = user_ltv['ltv'].quantile([0.25, 0.5, 0.75, 0.9]).to_dict()
        
        # Categorize users
        conditions = [
            user_ltv['ltv'] <= ltv_percentiles[0.25],
            user_ltv['ltv'] <= ltv_percentiles[0.5],
            user_ltv['ltv'] <= ltv_percentiles[0.75],
            user_ltv['ltv'] <= ltv_percentiles[0.9],
            user_ltv['ltv'] > ltv_percentiles[0.9]
        ]
        choices = ['Low', 'Below Average', 'Average', 'High', 'VIP']
        user_ltv['ltv_segment'] = np.select(conditions, choices, default='Average')
        
        # Segment analysis
        segment_stats = []
        for segment in ['Low', 'Below Average', 'Average', 'High', 'VIP']:
            segment_data = user_ltv[user_ltv['ltv_segment'] == segment]
            if len(segment_data) > 0:
                stats = {
                    'segment': segment,
                    'user_count': len(segment_data),
                    'avg_ltv': round(segment_data['ltv'].mean(), 2),
                    'total_revenue': round(segment_data['ltv'].sum(), 2),
                    'revenue_contribution': round(
                        segment_data['ltv'].sum() / user_ltv['ltv'].sum() * 100, 2
                    )
                }
                if 'profit' in segment_data.columns:
                    stats['avg_profit'] = round(segment_data['profit'].mean(), 2)
                    stats['avg_roi'] = round(segment_data['roi'].mean(), 2)
                
                segment_stats.append(stats)
        
        results = {
            'overall': {
                'avg_ltv': round(user_ltv['ltv'].mean(), 2),
                'median_ltv': round(user_ltv['ltv'].median(), 2),
                'total_revenue': round(user_ltv['ltv'].sum(), 2),
                'ltv_std': round(user_ltv['ltv'].std(), 2)
            },
            'percentiles': {
                '25th': round(ltv_percentiles[0.25], 2),
                '50th': round(ltv_percentiles[0.5], 2),
                '75th': round(ltv_percentiles[0.75], 2),
                '90th': round(ltv_percentiles[0.9], 2)
            },
            'segments': segment_stats
        }
        
        if 'profit' in user_ltv.columns:
            results['overall']['avg_profit'] = round(user_ltv['profit'].mean(), 2)
            results['overall']['total_profit'] = round(user_ltv['profit'].sum(), 2)
            results['overall']['avg_roi'] = round(user_ltv['roi'].mean(), 2)
        
        return results