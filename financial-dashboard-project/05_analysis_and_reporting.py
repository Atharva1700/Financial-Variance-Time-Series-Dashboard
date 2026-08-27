"""
Financial Analysis & Reporting Script
Generates comprehensive reports and visualizations from financial data

Main execution file that:
1. Loads data from database
2. Performs time-series analysis
3. Generates variance reports
4. Creates visualizations
5. Produces forecast analysis
"""

import pandas as pd
import numpy as np
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')

# Import custom modules
try:
    from generate_synthetic_data import SyntheticDataGenerator
    from timeseries_analysis import TimeSeriesAnalyzer, VarianceAnalyzer, generate_forecast_report
except ImportError:
    print("Note: Custom modules not found. Install dependencies with: pip install -r requirements.txt")


class FinancialAnalysisEngine:
    """Main engine for financial analysis and reporting"""
    
    def __init__(self, db_path='financial_data.db'):
        """Initialize with database connection"""
        self.db_path = db_path
        self.conn = None
        self.actuals_df = None
        self.forecasts_df = None
        self.departments_df = None
        self.categories_df = None
        
    def load_data(self):
        """Load all data from database"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.actuals_df = pd.read_sql_query("SELECT * FROM budget_actuals", self.conn)
            self.forecasts_df = pd.read_sql_query("SELECT * FROM budget_forecasts", self.conn)
            self.departments_df = pd.read_sql_query("SELECT * FROM departments", self.conn)
            self.categories_df = pd.read_sql_query("SELECT * FROM budget_categories", self.conn)
            
            # Convert date columns
            self.actuals_df['calendar_date'] = pd.to_datetime(self.actuals_df['calendar_date'])
            self.forecasts_df['forecast_date'] = pd.to_datetime(self.forecasts_df['forecast_date'])
            
            print("✓ Data loaded successfully")
            print(f"  - Actuals: {len(self.actuals_df)} records")
            print(f"  - Forecasts: {len(self.forecasts_df)} records")
            return True
        except Exception as e:
            print(f"✗ Error loading data: {e}")
            return False
    
    def generate_executive_summary(self):
        """Generate executive summary report"""
        report = []
        report.append("\n" + "="*80)
        report.append("EXECUTIVE SUMMARY - FINANCIAL VARIANCE ANALYSIS")
        report.append("="*80)
        report.append(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Key Metrics
        report.append("KEY FINANCIAL METRICS")
        report.append("-"*80)
        
        total_budgeted = self.actuals_df['budgeted_amount'].sum()
        total_actual = self.actuals_df['actual_amount'].sum()
        total_variance = total_actual - total_budgeted
        variance_pct = (total_variance / total_budgeted * 100) if total_budgeted != 0 else 0
        
        report.append(f"Total Budgeted:          ${total_budgeted:>18,.2f}")
        report.append(f"Total Actual:            ${total_actual:>18,.2f}")
        report.append(f"Total Variance:          ${total_variance:>18,.2f}")
        report.append(f"Variance Percentage:     {variance_pct:>18.2f}%\n")
        
        # Period Information
        report.append("ANALYSIS PERIOD")
        report.append("-"*80)
        report.append(f"Start Date: {self.actuals_df['calendar_date'].min().date()}")
        report.append(f"End Date:   {self.actuals_df['calendar_date'].max().date()}")
        report.append(f"Duration:   {len(self.actuals_df['calendar_date'].unique())} months\n")
        
        # Department Analysis
        report.append("VARIANCE BY DEPARTMENT")
        report.append("-"*80)
        dept_analysis = self.actuals_df.groupby('department_id').agg({
            'budgeted_amount': 'sum',
            'actual_amount': 'sum',
            'variance_amount': 'sum'
        }).round(2)
        
        for dept_id, row in dept_analysis.iterrows():
            dept_name = self.departments_df[self.departments_df['department_id'] == dept_id]['department_name'].values
            dept_name = dept_name[0] if len(dept_name) > 0 else f"Department {dept_id}"
            variance_pct_dept = (row['variance_amount'] / row['budgeted_amount'] * 100) if row['budgeted_amount'] != 0 else 0
            report.append(f"  {dept_name:<25} Var: ${row['variance_amount']:>12,.2f} ({variance_pct_dept:>6.2f}%)")
        
        report.append("\n")
        
        # Category Analysis
        report.append("VARIANCE BY CATEGORY")
        report.append("-"*80)
        cat_analysis = self.actuals_df.groupby('category_id').agg({
            'budgeted_amount': 'sum',
            'actual_amount': 'sum',
            'variance_amount': 'sum'
        }).sort_values('variance_amount', ascending=False).round(2)
        
        for cat_id, row in cat_analysis.iterrows():
            cat_name = self.categories_df[self.categories_df['category_id'] == cat_id]['category_name'].values
            cat_name = cat_name[0] if len(cat_name) > 0 else f"Category {cat_id}"
            variance_pct_cat = (row['variance_amount'] / row['budgeted_amount'] * 100) if row['budgeted_amount'] != 0 else 0
            report.append(f"  {cat_name:<30} Var: ${row['variance_amount']:>12,.2f} ({variance_pct_cat:>6.2f}%)")
        
        report.append("\n")
        
        # High Variance Records
        report.append("HIGH VARIANCE ALERTS (> 10% variance)")
        report.append("-"*80)
        high_var = self.actuals_df[np.abs(self.actuals_df['variance_percent']) > 10].sort_values('variance_percent', key=abs, ascending=False)
        
        if len(high_var) > 0:
            for idx, (_, row) in enumerate(high_var.head(10).iterrows(), 1):
                dept_name = self.departments_df[self.departments_df['department_id'] == row['department_id']]['department_name'].values[0]
                cat_name = self.categories_df[self.categories_df['category_id'] == row['category_id']]['category_name'].values[0]
                report.append(f"  {idx}. {row['calendar_date'].date()} | {dept_name:<20} | {cat_name:<25} | Var: {row['variance_percent']:>6.2f}%")
        else:
            report.append("  No records with variance > 10%")
        
        report.append("\n")
        
        # Forecast Summary
        if not self.forecasts_df.empty:
            report.append("FORECAST SUMMARY")
            report.append("-"*80)
            report.append(f"Total Forecasts: {len(self.forecasts_df)}")
            report.append(f"Forecast Period: {self.forecasts_df['forecast_date'].min().date()} to {self.forecasts_df['forecast_date'].max().date()}")
            
            confidence_counts = self.forecasts_df['confidence_level'].value_counts()
            for conf_level, count in confidence_counts.items():
                report.append(f"  {conf_level} Confidence: {count} records")
            
            report.append(f"\nTotal Forecasted Amount: ${self.forecasts_df['forecast_amount'].sum():,.2f}")
        
        report.append("\n" + "="*80 + "\n")
        
        return "\n".join(report)
    
    def generate_trend_analysis(self):
        """Analyze trends in variance data"""
        report = []
        report.append("\n" + "="*80)
        report.append("TREND ANALYSIS - VARIANCE PATTERNS")
        report.append("="*80 + "\n")
        
        # Monthly trend
        monthly_stats = self.actuals_df.groupby(self.actuals_df['calendar_date'].dt.to_period('M')).agg({
            'variance_amount': ['sum', 'mean', 'std'],
            'variance_percent': 'mean',
            'budgeted_amount': 'sum',
            'actual_amount': 'sum'
        })
        
        report.append("MONTHLY VARIANCE TREND")
        report.append("-"*80)
        report.append(f"{'Month':<15} {'Total Var':<18} {'Avg Var':<15} {'Var %':<10}")
        report.append("-"*80)
        
        for period, row in monthly_stats.tail(12).iterrows():
            total_var = row[('variance_amount', 'sum')]
            avg_var = row[('variance_amount', 'mean')]
            var_pct = row[('variance_percent', 'mean')]
            trend_arrow = "↑" if total_var > 0 else "↓"
            report.append(f"{str(period):<15} ${total_var:>15,.2f} {trend_arrow}  ${avg_var:>12,.2f}   {var_pct:>7.2f}%")
        
        report.append("\n" + "="*80 + "\n")
        
        return "\n".join(report)
    
    def generate_anomaly_report(self):
        """Identify and report anomalies"""
        report = []
        report.append("\n" + "="*80)
        report.append("ANOMALY DETECTION - UNUSUAL PATTERNS")
        report.append("="*80 + "\n")
        
        # Statistical anomaly detection
        mean = self.actuals_df['variance_percent'].mean()
        std = self.actuals_df['variance_percent'].std()
        threshold = 2.5  # Standard deviations
        
        anomalies = self.actuals_df[np.abs(self.actuals_df['variance_percent'] - mean) > threshold * std]
        
        report.append(f"Detection Method: {threshold}σ (Standard Deviations)")
        report.append(f"Mean Variance %: {mean:.2f}%")
        report.append(f"Std Dev: {std:.2f}%\n")
        report.append(f"Total Anomalies Found: {len(anomalies)}\n")
        
        if len(anomalies) > 0:
            report.append("TOP ANOMALIES")
            report.append("-"*80)
            report.append(f"{'Date':<15} {'Dept':<20} {'Category':<25} {'Variance %':<12} {'Severity':<12}")
            report.append("-"*80)
            
            for _, row in anomalies.nlargest(10, 'variance_percent').iterrows():
                dept_name = self.departments_df[self.departments_df['department_id'] == row['department_id']]['department_name'].values[0]
                cat_name = self.categories_df[self.categories_df['category_id'] == row['category_id']]['category_name'].values[0]
                severity = abs((row['variance_percent'] - mean) / std)
                report.append(f"{str(row['calendar_date'].date()):<15} {dept_name:<20} {cat_name:<25} {row['variance_percent']:>9.2f}%   {severity:.1f}σ")
        
        report.append("\n" + "="*80 + "\n")
        
        return "\n".join(report)
    
    def create_visualizations(self, output_dir='./visualizations'):
        """Create visualization plots"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (14, 8)
        
        print("\nGenerating visualizations...")
        
        # 1. Variance Trend Over Time
        fig, ax = plt.subplots(figsize=(14, 6))
        monthly_variance = self.actuals_df.groupby(self.actuals_df['calendar_date'].dt.to_period('M'))['variance_amount'].sum()
        monthly_variance.plot(kind='bar', ax=ax, color=['red' if x > 0 else 'green' for x in monthly_variance.values])
        ax.set_title('Monthly Variance Trend Over Time', fontsize=14, fontweight='bold')
        ax.set_xlabel('Month')
        ax.set_ylabel('Variance Amount ($)')
        ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(f'{output_dir}/01_variance_trend.png', dpi=300)
        plt.close()
        print(f"  ✓ Saved: 01_variance_trend.png")
        
        # 2. Variance by Department
        fig, ax = plt.subplots(figsize=(12, 6))
        dept_variance = self.actuals_df.groupby('department_id')['variance_amount'].sum().sort_values()
        dept_variance.index = [self.departments_df[self.departments_df['department_id']==d]['department_name'].values[0] for d in dept_variance.index]
        dept_variance.plot(kind='barh', ax=ax, color=['red' if x > 0 else 'green' for x in dept_variance.values])
        ax.set_title('Total Variance by Department', fontsize=14, fontweight='bold')
        ax.set_xlabel('Variance Amount ($)')
        ax.axvline(x=0, color='black', linestyle='-', linewidth=0.8)
        plt.tight_layout()
        plt.savefig(f'{output_dir}/02_variance_by_department.png', dpi=300)
        plt.close()
        print(f"  ✓ Saved: 02_variance_by_department.png")
        
        # 3. Variance % Distribution
        fig, ax = plt.subplots(figsize=(12, 6))
        self.actuals_df['variance_percent'].hist(bins=30, ax=ax, color='steelblue', edgecolor='black')
        ax.set_title('Distribution of Variance Percentage', fontsize=14, fontweight='bold')
        ax.set_xlabel('Variance %')
        ax.set_ylabel('Frequency')
        ax.axvline(x=0, color='red', linestyle='--', linewidth=2, label='Zero Variance')
        ax.legend()
        plt.tight_layout()
        plt.savefig(f'{output_dir}/03_variance_distribution.png', dpi=300)
        plt.close()
        print(f"  ✓ Saved: 03_variance_distribution.png")
        
        # 4. Budgeted vs Actual Over Time (by top department)
        top_dept = self.actuals_df.groupby('department_id')['actual_amount'].sum().idxmax()
        dept_data = self.actuals_df[self.actuals_df['department_id'] == top_dept].sort_values('calendar_date')
        
        fig, ax = plt.subplots(figsize=(14, 6))
        ax.plot(dept_data['calendar_date'], dept_data['budgeted_amount'], marker='o', label='Budgeted', linewidth=2)
        ax.plot(dept_data['calendar_date'], dept_data['actual_amount'], marker='s', label='Actual', linewidth=2)
        ax.fill_between(dept_data['calendar_date'], dept_data['budgeted_amount'], dept_data['actual_amount'], alpha=0.3)
        
        dept_name = self.departments_df[self.departments_df['department_id']==top_dept]['department_name'].values[0]
        ax.set_title(f'Budgeted vs Actual - {dept_name}', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date')
        ax.set_ylabel('Amount ($)')
        ax.legend()
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(f'{output_dir}/04_budget_vs_actual.png', dpi=300)
        plt.close()
        print(f"  ✓ Saved: 04_budget_vs_actual.png")
        
        # 5. Variance by Category
        fig, ax = plt.subplots(figsize=(12, 6))
        cat_variance = self.actuals_df.groupby('category_id')['variance_amount'].sum().sort_values(ascending=True)
        cat_variance.index = [self.categories_df[self.categories_df['category_id']==c]['category_name'].values[0] for c in cat_variance.index]
        cat_variance.plot(kind='barh', ax=ax, color='coral')
        ax.set_title('Total Variance by Category', fontsize=14, fontweight='bold')
        ax.set_xlabel('Variance Amount ($)')
        ax.axvline(x=0, color='black', linestyle='-', linewidth=0.8)
        plt.tight_layout()
        plt.savefig(f'{output_dir}/05_variance_by_category.png', dpi=300)
        plt.close()
        print(f"  ✓ Saved: 05_variance_by_category.png")
        
        # 6. Forecast Distribution
        if not self.forecasts_df.empty:
            fig, ax = plt.subplots(figsize=(12, 6))
            conf_counts = self.forecasts_df['confidence_level'].value_counts()
            colors = {'High': '#2ecc71', 'Medium': '#f39c12', 'Low': '#e74c3c'}
            conf_counts.plot(kind='bar', ax=ax, color=[colors.get(c, 'blue') for c in conf_counts.index])
            ax.set_title('Forecast Distribution by Confidence Level', fontsize=14, fontweight='bold')
            ax.set_ylabel('Number of Forecasts')
            ax.set_xlabel('Confidence Level')
            plt.xticks(rotation=0)
            plt.tight_layout()
            plt.savefig(f'{output_dir}/06_forecast_confidence.png', dpi=300)
            plt.close()
            print(f"  ✓ Saved: 06_forecast_confidence.png")
        
        print("✓ All visualizations generated successfully")
    
    def generate_full_report(self, output_file='financial_analysis_report.txt'):
        """Generate comprehensive report"""
        report_content = []
        report_content.append(self.generate_executive_summary())
        report_content.append(self.generate_trend_analysis())
        report_content.append(self.generate_anomaly_report())
        
        full_report = "\n".join(report_content)
        
        with open(output_file, 'w') as f:
            f.write(full_report)
        
        print(f"✓ Full report saved to: {output_file}")
        return full_report
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()


def main():
    """Main execution"""
    print("="*80)
    print("FINANCIAL VARIANCE & TIME-SERIES ANALYSIS ENGINE")
    print("="*80)
    
    # Check if data exists, if not generate it
    import os
    if not os.path.exists('financial_data.db'):
        print("\nDatabase not found. Generating synthetic data...")
        generator = SyntheticDataGenerator(
            start_date='2022-01-01',
            end_date='2024-08-31'
        )
        data = generator.generate_all_data()
        
        # Export to SQLite
        import sqlite3
        conn = sqlite3.connect('financial_data.db')
        for table_name, df in data.items():
            df.to_sql(table_name, conn, if_exists='replace', index=False)
        conn.close()
        print("✓ Synthetic data generated and saved")
    
    # Initialize analysis engine
    engine = FinancialAnalysisEngine('financial_data.db')
    
    # Load data
    if not engine.load_data():
        print("Failed to load data")
        return
    
    # Generate reports
    print("\nGenerating analysis reports...")
    report = engine.generate_full_report()
    print("\n" + report)
    
    # Create visualizations
    engine.create_visualizations()
    
    # Close connection
    engine.close()
    
    print("\n" + "="*80)
    print("Analysis complete! Check output files:")
    print("  - financial_analysis_report.txt")
    print("  - visualizations/ (directory with PNG charts)")
    print("="*80)


if __name__ == '__main__':
    main()
