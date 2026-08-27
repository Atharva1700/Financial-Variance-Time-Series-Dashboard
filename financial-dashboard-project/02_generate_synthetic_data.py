"""
Financial Variance & Time-Series Dashboard
Synthetic Data Generator for Testing and Development

Generates realistic financial data with:
- Historical actuals with seasonal patterns
- Budget variances reflecting real business fluctuations
- Forecast data with confidence levels
- Multiple departments and cost categories
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sqlite3
import warnings

warnings.filterwarnings('ignore')

# Set random seed for reproducibility
np.random.seed(42)

class SyntheticDataGenerator:
    def __init__(self, start_date='2022-01-01', end_date='2024-08-31', num_departments=5):
        """Initialize the data generator"""
        self.start_date = pd.to_datetime(start_date)
        self.end_date = pd.to_datetime(end_date)
        self.num_departments = num_departments
        self.date_range = pd.date_range(start=self.start_date, end=self.end_date, freq='MS')
        
    def generate_departments(self):
        """Generate department master data"""
        departments = [
            {'department_id': 1, 'department_name': 'Operations', 'cost_center': 'CC-001', 'budget_owner': 'John Smith'},
            {'department_id': 2, 'department_name': 'Engineering', 'cost_center': 'CC-002', 'budget_owner': 'Sarah Johnson'},
            {'department_id': 3, 'department_name': 'Sales & Marketing', 'cost_center': 'CC-003', 'budget_owner': 'Michael Chen'},
            {'department_id': 4, 'department_name': 'Finance', 'cost_center': 'CC-004', 'budget_owner': 'Emma Williams'},
            {'department_id': 5, 'department_name': 'Human Resources', 'cost_center': 'CC-005', 'budget_owner': 'Lisa Anderson'},
        ]
        return pd.DataFrame(departments)
    
    def generate_categories(self):
        """Generate budget category master data"""
        categories = [
            {'category_id': 1, 'category_name': 'Salaries & Benefits', 'category_type': 'Personnel'},
            {'category_id': 2, 'category_name': 'Software & Licenses', 'category_type': 'Technology'},
            {'category_id': 3, 'category_name': 'Travel & Facilities', 'category_type': 'Operations'},
            {'category_id': 4, 'category_name': 'Marketing & Advertising', 'category_type': 'Business Dev'},
            {'category_id': 5, 'category_name': 'Equipment & Hardware', 'category_type': 'Capital'},
            {'category_id': 6, 'category_name': 'Professional Services', 'category_type': 'Consulting'},
        ]
        return pd.DataFrame(categories)
    
    def generate_budget_actuals(self):
        """Generate historical budget vs actual data with realistic variances"""
        records = []
        
        # Budget base amounts (monthly) by department and category
        budget_matrix = {
            (1, 1): 500000,   # Ops, Salaries
            (1, 3): 50000,    # Ops, Travel
            (1, 5): 30000,    # Ops, Equipment
            (2, 1): 800000,   # Engineering, Salaries
            (2, 2): 100000,   # Engineering, Software
            (2, 5): 75000,    # Engineering, Equipment
            (3, 1): 400000,   # Sales, Salaries
            (3, 4): 150000,   # Sales, Marketing
            (3, 3): 80000,    # Sales, Travel
            (4, 1): 250000,   # Finance, Salaries
            (4, 6): 40000,    # Finance, Services
            (5, 1): 200000,   # HR, Salaries
            (5, 6): 30000,    # HR, Services
        }
        
        for date in self.date_range:
            fiscal_year = date.year
            fiscal_month = date.month
            
            for (dept_id, cat_id), base_budget in budget_matrix.items():
                # Apply seasonal adjustments
                seasonal_factor = 1.0 + 0.15 * np.sin(2 * np.pi * fiscal_month / 12)
                budgeted = base_budget * seasonal_factor
                
                # Generate actual with variance
                # 70% within ±5%, 20% within ±10%, 10% extreme
                variance_type = np.random.choice(['normal', 'moderate', 'extreme'], p=[0.70, 0.20, 0.10])
                
                if variance_type == 'normal':
                    variance_pct = np.random.normal(loc=0, scale=0.04)
                elif variance_type == 'moderate':
                    variance_pct = np.random.normal(loc=0.02, scale=0.08)
                else:
                    variance_pct = np.random.uniform(-0.20, 0.25)
                
                actual = budgeted * (1 + variance_pct)
                
                # Add some random noise for realism
                actual += np.random.normal(0, budgeted * 0.01)
                
                records.append({
                    'department_id': dept_id,
                    'category_id': cat_id,
                    'fiscal_year': fiscal_year,
                    'fiscal_month': fiscal_month,
                    'calendar_date': date,
                    'budgeted_amount': round(max(0, budgeted), 2),
                    'actual_amount': round(max(0, actual), 2),
                    'status': 'Closed'
                })
        
        df = pd.DataFrame(records)
        df['variance_amount'] = df['actual_amount'] - df['budgeted_amount']
        df['variance_percent'] = (df['variance_amount'] / df['budgeted_amount'] * 100).round(2)
        
        return df
    
    def generate_forecasts(self, actuals_df):
        """Generate forecast data using time-series projections"""
        records = []
        
        # Get the latest actual data to base forecasts on
        latest_date = actuals_df['calendar_date'].max()
        forecast_start = latest_date + pd.DateOffset(months=1)
        forecast_end = latest_date + pd.DateOffset(months=12)
        forecast_dates = pd.date_range(start=forecast_start, end=forecast_end, freq='MS')
        
        # Group actuals for trend calculation
        recent_actuals = actuals_df[actuals_df['calendar_date'] >= latest_date - pd.DateOffset(months=12)]
        
        for _, row in recent_actuals.groupby(['department_id', 'category_id']).apply(lambda x: x.iloc[-1:]).reset_index(drop=True).iterrows():
            dept_id = row['department_id']
            cat_id = row['category_id']
            last_actual = row['actual_amount']
            
            # Calculate trend from last 6 months
            dept_cat_history = actuals_df[
                (actuals_df['department_id'] == dept_id) & 
                (actuals_df['category_id'] == cat_id) &
                (actuals_df['calendar_date'] >= latest_date - pd.DateOffset(months=6))
            ].sort_values('calendar_date')
            
            if len(dept_cat_history) > 1:
                trend = (dept_cat_history['actual_amount'].iloc[-1] - dept_cat_history['actual_amount'].iloc[0]) / len(dept_cat_history)
            else:
                trend = 0
            
            # Generate forecasts
            for i, forecast_date in enumerate(forecast_dates):
                fiscal_year = forecast_date.year
                fiscal_month = forecast_date.month
                
                # Base forecast on trend + seasonal
                seasonal_factor = 1.0 + 0.15 * np.sin(2 * np.pi * fiscal_month / 12)
                forecast_amount = (last_actual + trend * (i + 1)) * seasonal_factor
                
                # Higher confidence for nearer forecasts
                months_ahead = (forecast_date.year - latest_date.year) * 12 + (forecast_date.month - latest_date.month)
                if months_ahead <= 3:
                    confidence = 'High'
                elif months_ahead <= 6:
                    confidence = 'Medium'
                else:
                    confidence = 'Low'
                
                records.append({
                    'department_id': dept_id,
                    'category_id': cat_id,
                    'fiscal_year': fiscal_year,
                    'fiscal_month': fiscal_month,
                    'forecast_date': forecast_date,
                    'forecast_amount': round(max(0, forecast_amount), 2),
                    'confidence_level': confidence,
                    'model_type': 'Linear Trend + Seasonal'
                })
        
        return pd.DataFrame(records)
    
    def generate_all_data(self):
        """Generate all datasets"""
        print("Generating synthetic financial data...")
        
        departments = self.generate_departments()
        categories = self.generate_categories()
        actuals = self.generate_budget_actuals()
        forecasts = self.generate_forecasts(actuals)
        
        print(f"✓ Generated {len(departments)} departments")
        print(f"✓ Generated {len(categories)} budget categories")
        print(f"✓ Generated {len(actuals)} actual records ({len(actuals)} months × departments/categories)")
        print(f"✓ Generated {len(forecasts)} forecast records")
        
        return {
            'departments': departments,
            'categories': categories,
            'actuals': actuals,
            'forecasts': forecasts
        }


def export_to_sqlite(data_dict, db_path='financial_data.db'):
    """Export generated data to SQLite database"""
    print(f"\nExporting to SQLite: {db_path}")
    
    conn = sqlite3.connect(db_path)
    
    for table_name, df in data_dict.items():
        df.to_sql(table_name, conn, if_exists='replace', index=False)
        print(f"✓ Exported {table_name}: {len(df)} rows")
    
    conn.close()


def export_to_csv(data_dict, output_dir='./data'):
    """Export generated data to CSV files"""
    import os
    
    os.makedirs(output_dir, exist_ok=True)
    print(f"\nExporting to CSV: {output_dir}/")
    
    for table_name, df in data_dict.items():
        csv_path = os.path.join(output_dir, f"{table_name}.csv")
        df.to_csv(csv_path, index=False)
        print(f"✓ Exported {table_name}: {csv_path}")


if __name__ == '__main__':
    # Generate data
    generator = SyntheticDataGenerator(
        start_date='2022-01-01',
        end_date='2024-08-31',
        num_departments=5
    )
    
    data = generator.generate_all_data()
    
    # Export to multiple formats
    export_to_sqlite(data, 'financial_data.db')
    export_to_csv(data, './data')
    
    print("\n" + "="*60)
    print("Data generation complete!")
    print("="*60)
    print("\nData Summary:")
    print(f"Departments: {len(data['departments'])}")
    print(f"Categories: {len(data['categories'])}")
    print(f"Historical Records: {len(data['actuals'])}")
    print(f"Forecast Records: {len(data['forecasts'])}")
    print(f"Date Range: {data['actuals']['calendar_date'].min().date()} to {data['actuals']['calendar_date'].max().date()}")
