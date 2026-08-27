"""
Time-Series Analysis & Forecasting Module
Budget Variance Prediction and Trend Analysis

Implements:
- Seasonal decomposition
- ARIMA/SARIMA forecasting
- Variance trend detection
- Confidence intervals
"""

import pandas as pd
import numpy as np
from scipy import stats
from sklearn.metrics import mean_absolute_error, mean_squared_error
import sqlite3
import warnings

warnings.filterwarnings('ignore')

try:
    from statsmodels.tsa.seasonal import seasonal_decompose, MSTL
    from statsmodels.tsa.arima.model import ARIMA
    from statsmodels.tsa.statespace.sarimax import SARIMAX
    STATSMODELS_AVAILABLE = True
except ImportError:
    print("Warning: statsmodels not available. Install with: pip install statsmodels")
    STATSMODELS_AVAILABLE = False


class TimeSeriesAnalyzer:
    """Analyze financial time-series data and detect trends"""
    
    def __init__(self, df, date_col='calendar_date', value_col='actual_amount'):
        """
        Initialize analyzer with time-series data
        
        Args:
            df: DataFrame with time-series data
            date_col: Column name for dates
            value_col: Column name for values to analyze
        """
        self.df = df.copy()
        self.df[date_col] = pd.to_datetime(df[date_col])
        self.df = self.df.sort_values(date_col)
        self.date_col = date_col
        self.value_col = value_col
        
    def calculate_moving_averages(self, periods=[3, 6, 12]):
        """Calculate moving averages for trend detection"""
        results = {}
        for period in periods:
            col_name = f'ma_{period}m'
            results[col_name] = self.df[self.value_col].rolling(window=period, min_periods=1).mean()
        return pd.DataFrame(results, index=self.df.index)
    
    def calculate_variance_metrics(self):
        """Calculate rolling variance and coefficient of variation"""
        window = 6
        rolling_variance = self.df[self.value_col].rolling(window=window, min_periods=1).var()
        rolling_mean = self.df[self.value_col].rolling(window=window, min_periods=1).mean()
        cv = (np.sqrt(rolling_variance) / rolling_mean * 100).fillna(0)
        
        return pd.DataFrame({
            'rolling_variance': rolling_variance,
            'rolling_std': np.sqrt(rolling_variance),
            'coefficient_of_variation': cv
        }, index=self.df.index)
    
    def detect_anomalies(self, threshold_std=2.5):
        """Detect anomalies using statistical methods"""
        mean = self.df[self.value_col].mean()
        std = self.df[self.value_col].std()
        
        z_scores = np.abs((self.df[self.value_col] - mean) / std)
        anomalies = z_scores > threshold_std
        
        return pd.DataFrame({
            'is_anomaly': anomalies,
            'z_score': z_scores,
            'anomaly_severity': z_scores * (z_scores > threshold_std)
        }, index=self.df.index)
    
    def seasonal_decomposition(self, period=12):
        """Perform seasonal decomposition"""
        if not STATSMODELS_AVAILABLE:
            return None
        
        try:
            # Ensure sufficient data
            if len(self.df) < 2 * period:
                print(f"Warning: Insufficient data for decomposition. Need at least {2*period} points, have {len(self.df)}")
                return None
            
            decomposition = seasonal_decompose(
                self.df[self.value_col],
                model='additive',
                period=period
            )
            
            return pd.DataFrame({
                'original': decomposition.observed,
                'trend': decomposition.trend,
                'seasonal': decomposition.seasonal,
                'residual': decomposition.resid
            }, index=self.df.index)
        except Exception as e:
            print(f"Decomposition error: {e}")
            return None
    
    def forecast_arima(self, periods=12, order=(1, 1, 1)):
        """ARIMA forecasting"""
        if not STATSMODELS_AVAILABLE:
            print("statsmodels required for ARIMA forecasting")
            return None
        
        try:
            model = ARIMA(self.df[self.value_col], order=order)
            results = model.fit()
            
            forecast = results.get_forecast(steps=periods)
            forecast_df = forecast.summary_frame()
            
            return {
                'forecast': forecast_df['mean'].values,
                'conf_lower': forecast_df['mean_ci_lower'].values,
                'conf_upper': forecast_df['mean_ci_upper'].values,
                'model_summary': str(results.summary())
            }
        except Exception as e:
            print(f"ARIMA forecast error: {e}")
            return None
    
    def forecast_sarima(self, periods=12, seasonal_order=(1, 1, 1, 12)):
        """SARIMA forecasting with seasonal components"""
        if not STATSMODELS_AVAILABLE:
            print("statsmodels required for SARIMA forecasting")
            return None
        
        try:
            model = SARIMAX(
                self.df[self.value_col],
                order=(1, 1, 1),
                seasonal_order=seasonal_order
            )
            results = model.fit(disp=False)
            
            forecast = results.get_forecast(steps=periods)
            forecast_df = forecast.summary_frame()
            
            return {
                'forecast': forecast_df['mean'].values,
                'conf_lower': forecast_df['mean_ci_lower'].values,
                'conf_upper': forecast_df['mean_ci_upper'].values,
                'model_summary': str(results.summary())
            }
        except Exception as e:
            print(f"SARIMA forecast error: {e}")
            return None
    
    def linear_trend_forecast(self, periods=12):
        """Simple linear regression forecast"""
        x = np.arange(len(self.df)).reshape(-1, 1)
        y = self.df[self.value_col].values
        
        # Fit linear model
        coeffs = np.polyfit(x.flatten(), y, 1)
        poly = np.poly1d(coeffs)
        
        # Calculate residuals
        residuals = y - poly(x.flatten())
        residual_std = np.std(residuals)
        
        # Forecast
        future_x = np.arange(len(self.df), len(self.df) + periods)
        forecast_values = poly(future_x)
        
        # Confidence intervals (95%)
        conf_margin = 1.96 * residual_std
        
        return {
            'forecast': forecast_values,
            'conf_lower': forecast_values - conf_margin,
            'conf_upper': forecast_values + conf_margin,
            'slope': coeffs[0],
            'intercept': coeffs[1]
        }
    
    def calculate_mape(self, y_true, y_pred):
        """Mean Absolute Percentage Error"""
        mask = y_true != 0
        return np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100
    
    def get_summary_statistics(self):
        """Get comprehensive summary statistics"""
        return {
            'count': len(self.df),
            'mean': self.df[self.value_col].mean(),
            'median': self.df[self.value_col].median(),
            'std_dev': self.df[self.value_col].std(),
            'variance': self.df[self.value_col].var(),
            'min': self.df[self.value_col].min(),
            'max': self.df[self.value_col].max(),
            'q25': self.df[self.value_col].quantile(0.25),
            'q75': self.df[self.value_col].quantile(0.75),
            'skewness': stats.skew(self.df[self.value_col].dropna()),
            'kurtosis': stats.kurtosis(self.df[self.value_col].dropna())
        }


class VarianceAnalyzer:
    """Analyze budget variances across time and departments"""
    
    def __init__(self, actuals_df):
        """
        Initialize with actuals data
        
        Args:
            actuals_df: DataFrame with columns:
                - actual_amount, budgeted_amount, variance_amount, variance_percent
        """
        self.df = actuals_df.copy()
        self.df['variance_amount'] = self.df['actual_amount'] - self.df['budgeted_amount']
        self.df['variance_percent'] = (self.df['variance_amount'] / self.df['budgeted_amount'] * 100).replace([np.inf, -np.inf], 0)
    
    def variance_by_department(self):
        """Aggregate variance by department"""
        return self.df.groupby('department_id').agg({
            'budgeted_amount': 'sum',
            'actual_amount': 'sum',
            'variance_amount': ['sum', 'mean', 'std'],
            'variance_percent': ['mean', 'min', 'max']
        }).round(2)
    
    def variance_by_category(self):
        """Aggregate variance by category"""
        return self.df.groupby('category_id').agg({
            'budgeted_amount': 'sum',
            'actual_amount': 'sum',
            'variance_amount': ['sum', 'mean', 'std'],
            'variance_percent': ['mean', 'min', 'max']
        }).round(2)
    
    def variance_by_month(self):
        """Trend of variance by month"""
        return self.df.groupby('calendar_date').agg({
            'variance_amount': ['sum', 'mean', 'count'],
            'variance_percent': 'mean'
        }).round(2)
    
    def high_variance_records(self, threshold_pct=10):
        """Identify records exceeding variance threshold"""
        high_variance = self.df[np.abs(self.df['variance_percent']) > threshold_pct].sort_values('variance_percent', key=abs, ascending=False)
        return high_variance[['calendar_date', 'department_id', 'category_id', 'budgeted_amount', 'actual_amount', 'variance_percent']]
    
    def variance_trend_analysis(self, groupby_cols=['calendar_date']):
        """Analyze variance trends"""
        grouped = self.df.groupby(groupby_cols).agg({
            'variance_amount': ['sum', 'mean', 'std', 'count'],
            'variance_percent': ['mean', 'min', 'max']
        })
        return grouped.round(2)


def generate_forecast_report(actuals_df, forecast_df, output_file='forecast_report.txt'):
    """Generate comprehensive forecast report"""
    
    report = []
    report.append("="*70)
    report.append("FINANCIAL VARIANCE & FORECASTING REPORT")
    report.append("="*70)
    report.append(f"Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Overall Statistics
    report.append("OVERALL STATISTICS")
    report.append("-"*70)
    report.append(f"Data Period: {actuals_df['calendar_date'].min().date()} to {actuals_df['calendar_date'].max().date()}")
    report.append(f"Total Records: {len(actuals_df)}")
    report.append(f"Total Budgeted: ${actuals_df['budgeted_amount'].sum():,.2f}")
    report.append(f"Total Actual: ${actuals_df['actual_amount'].sum():,.2f}")
    report.append(f"Total Variance: ${actuals_df['variance_amount'].sum():,.2f}")
    report.append(f"Average Variance %: {actuals_df['variance_percent'].mean():.2f}%\n")
    
    # Variance Analysis
    report.append("VARIANCE ANALYSIS BY DEPARTMENT")
    report.append("-"*70)
    dept_variance = VarianceAnalyzer(actuals_df).variance_by_department()
    report.append(str(dept_variance))
    report.append("\n")
    
    # Forecast Summary
    if not forecast_df.empty:
        report.append("FORECAST SUMMARY")
        report.append("-"*70)
        report.append(f"Forecast Period: {forecast_df['forecast_date'].min().date()} to {forecast_df['forecast_date'].max().date()}")
        report.append(f"Total Forecast Records: {len(forecast_df)}")
        report.append(f"Average Forecast Amount: ${forecast_df['forecast_amount'].mean():,.2f}")
        report.append(f"High Confidence Forecasts: {len(forecast_df[forecast_df['confidence_level']=='High'])}")
        report.append(f"Medium Confidence Forecasts: {len(forecast_df[forecast_df['confidence_level']=='Medium'])}")
        report.append(f"Low Confidence Forecasts: {len(forecast_df[forecast_df['confidence_level']=='Low'])}\n")
    
    report_text = "\n".join(report)
    
    with open(output_file, 'w') as f:
        f.write(report_text)
    
    return report_text


if __name__ == '__main__':
    # Example usage
    print("Time-Series Analysis Module")
    print("="*60)
    print("\nThis module provides:")
    print("✓ Seasonal decomposition")
    print("✓ ARIMA/SARIMA forecasting")
    print("✓ Variance trend analysis")
    print("✓ Anomaly detection")
    print("\nImport and use with your data:")
    print("  from timeseries_analysis import TimeSeriesAnalyzer, VarianceAnalyzer")
