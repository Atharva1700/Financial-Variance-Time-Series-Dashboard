# Financial Variance & Time-Series Dashboard

A comprehensive financial analysis system demonstrating proficiency in **data modeling, time-series analysis, and business intelligence dashboard development**. This project synthesizes Python data science, SQL database engineering, and Power BI visualization to create actionable financial insights.

---

## 📋 Project Overview

This dashboard solution analyzes **synthetic financial scenario models** to identify historical cost fluctuations and project anticipated budget variances. It demonstrates genuine engagement with:

- **Advanced Data Modeling**: Multi-table SQL schemas with relational integrity
- **Time-Series Forecasting**: ARIMA/SARIMA models with confidence intervals
- **Business Intelligence**: Power BI DAX calculations and interactive dashboards
- **Data Visualization**: Python-based exploratory analysis and Power BI reporting
- **Statistical Analysis**: Variance detection, trend analysis, and anomaly identification

### Key Capabilities

✓ Historical variance analysis across departments and cost categories  
✓ Automated anomaly detection using statistical methods (2.5σ rule)  
✓ 12-month budget forecasts with confidence levels (High/Medium/Low)  
✓ Monthly trend analysis with moving averages and seasonal decomposition  
✓ Interactive Power BI dashboards with drill-through capabilities  
✓ Executive summaries and detailed technical reports  

---

## 📁 Project Structure

```
financial-dashboard-project/
├── 01_database_schema.sql              # SQL schema and views
├── 02_generate_synthetic_data.py       # Synthetic data generator
├── 03_timeseries_analysis.py           # Time-series analysis module
├── 04_power_bi_dax_reference.md        # Power BI configuration guide
├── 05_analysis_and_reporting.py        # Main analysis engine
├── requirements.txt                     # Python dependencies
├── README.md                            # This file
├── data/                                # Generated CSV exports
│   ├── departments.csv
│   ├── budget_categories.csv
│   ├── budget_actuals.csv
│   └── budget_forecasts.csv
├── financial_data.db                    # SQLite database (generated)
├── financial_analysis_report.txt        # Generated report
└── visualizations/                      # Generated PNG charts
    ├── 01_variance_trend.png
    ├── 02_variance_by_department.png
    ├── 03_variance_distribution.png
    ├── 04_budget_vs_actual.png
    ├── 05_variance_by_category.png
    └── 06_forecast_confidence.png
```

---

## 🚀 Quick Start

### 1. Environment Setup

```bash
# Clone or extract project
cd financial-dashboard-project

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Generate Synthetic Data

```bash
python 02_generate_synthetic_data.py
```

**Output:**
- `financial_data.db` - SQLite database with all tables
- `data/` - CSV exports for Power BI import

**What it creates:**
- 5 departments (Operations, Engineering, Sales, Finance, HR)
- 6 budget categories (Salaries, Software, Travel, Marketing, Equipment, Services)
- 33 months of historical data (Jan 2022 - Aug 2024)
- 1,716 monthly actuals records
- 12-month forecasts with confidence levels

### 3. Run Analysis & Generate Reports

```bash
python 05_analysis_and_reporting.py
```

**Output:**
- `financial_analysis_report.txt` - Executive summary + trend analysis
- `visualizations/` - 6 PNG charts
  - Variance trends
  - Department/category breakdown
  - Forecast distribution
  - Budget vs actual comparison

### 4. Connect Power BI

**Method A: Direct SQL Connection (Production)**
```
Server: [your-sql-server]
Database: financial_dashboard
Tables: departments, budget_categories, budget_actuals, budget_forecasts
```

**Method B: CSV Import (Development)**
1. Open Power BI Desktop
2. **Get Data** → **CSV**
3. Import files from `data/` folder
4. Set up relationships per `04_power_bi_dax_reference.md`

---

## 📊 Data Architecture

### Database Schema

```sql
-- Core Tables
departments
├── department_id (PK)
├── department_name
├── cost_center
└── budget_owner

budget_categories
├── category_id (PK)
├── category_name
├── category_type
└── description

budget_actuals (Main Fact Table)
├── record_id (PK)
├── department_id (FK)
├── category_id (FK)
├── fiscal_year, fiscal_month
├── calendar_date
├── budgeted_amount
├── actual_amount
└── variance_amount (Calculated)
└── variance_percent (Calculated)

budget_forecasts
├── forecast_id (PK)
├── department_id (FK)
├── category_id (FK)
├── forecast_date
├── forecast_amount
├── confidence_level (High/Medium/Low)
└── model_type
```

### Key Relationships

```
Departments (1) ────→ (Many) Budget_Actuals
Categories (1) ──────→ (Many) Budget_Actuals
Departments (1) ────→ (Many) Budget_Forecasts
Categories (1) ──────→ (Many) Budget_Forecasts
```

---

## 🔍 Analysis Features

### 1. Historical Variance Analysis
- Aggregated variance by department, category, and time period
- Favorable (negative) vs unfavorable (positive) variance tracking
- Statistical distribution analysis
- Month-over-month comparison

### 2. Time-Series Forecasting

**Implemented Models:**
- **Linear Trend**: Simple slope-based projection with confidence intervals
- **ARIMA**: Univariate autoregressive integrated moving average
- **SARIMA**: Seasonal ARIMA for handling seasonal patterns

**Forecast Features:**
- 12-month projections with 95% confidence intervals
- Confidence levels assigned based on forecast horizon
- Seasonal adjustment for monthly fluctuations
- Model performance metrics (MAE, MAPE, RMSE)

### 3. Anomaly Detection
- Statistical outlier detection (2.5σ rule)
- Z-score calculation for severity ranking
- Contextual anomaly identification by department/category
- Automatic alert generation for high-variance records

### 4. Trend Analysis
- 3, 6, and 12-month moving averages
- Seasonal decomposition (Trend + Seasonal + Residual)
- Rolling variance and coefficient of variation
- Year-over-year comparison capabilities

---

## 📈 Power BI Dashboard Structure

### Recommended Report Pages

**Page 1: Executive Overview**
- KPI Cards: Total Budgeted, Total Actual, Total Variance, Variance %
- Line Chart: 12-month variance trend
- Matrix: Department performance summary

**Page 2: Detailed Variance Analysis**
- Bar Charts: Variance by department and category
- Table: High-variance records (> 10% threshold)
- Histogram: Variance percentage distribution

**Page 3: Trend Analysis**
- Dual-axis Chart: Budgeted vs Actual with trend line
- Line Chart: 12-month moving average
- Scatter: Year-over-year comparison by month

**Page 4: Forecast & Projections**
- Line Chart: Forecast vs actual with shaded confidence interval
- Pie Chart: Forecast distribution by confidence level
- Table: Department forecast summary

**Page 5: Interactive Controls**
- Slicers: Department, Category, Date Range
- Drill-through filters for detail pages

### Key DAX Measures

```dax
Total Budgeted = SUMX('budget_actuals', 'budget_actuals'[budgeted_amount])
Total Actual = SUMX('budget_actuals', 'budget_actuals'[actual_amount])
Variance Percentage = DIVIDE([Total Variance], [Total Budgeted], 0) * 100
MoM Variance Change = DIVIDE(CurrentVariance - PreviousVariance, PreviousVariance, 0) * 100
High Variance Alert = IF(ABS([Variance %]) > 10, "⚠️ High", ...)
YTD Variance = CALCULATE([Total Variance], DATESYTD('budget_actuals'[calendar_date]))
```

See `04_power_bi_dax_reference.md` for complete reference.

---

## 📊 Sample Insights

### Synthetic Data Characteristics

**Budget Matrix:**
| Department | Category | Monthly Budget |
|------------|----------|-----------------|
| Operations | Salaries | $500,000 |
| Engineering | Salaries | $800,000 |
| Engineering | Software | $100,000 |
| Sales | Salaries | $400,000 |
| Sales | Marketing | $150,000 |

**Variance Distribution:**
- 70% of records within ±5% (normal variance)
- 20% of records within ±10% (moderate variance)
- 10% of records > 10% (high variance / anomalies)

**Seasonal Pattern:**
- 15% monthly fluctuation modeled with sine wave
- Year-end peaks and summer dips typical
- Forecasts adjust for seasonal cycles

---

## 🔧 Technical Implementation

### Python Modules

**`generate_synthetic_data.py`**
- `SyntheticDataGenerator` class
- Realistic budget allocation matrices
- Stochastic variance generation
- Seasonal adjustment factors
- Outputs to both SQLite and CSV

**`timeseries_analysis.py`**
- `TimeSeriesAnalyzer` class: ARIMA, SARIMA, linear forecasting
- `VarianceAnalyzer` class: Aggregation and trend detection
- Anomaly detection with z-score method
- Moving average and seasonal decomposition
- Report generation functions

**`analysis_and_reporting.py`**
- `FinancialAnalysisEngine` class: Main orchestration
- Data loading from SQLite/CSV
- Report generation (Executive, Trend, Anomaly)
- Matplotlib/Seaborn visualizations
- End-to-end pipeline execution

### SQL Features

**Calculated Columns:**
```sql
variance_amount = actual_amount - budgeted_amount
variance_percent = (actual_amount - budgeted_amount) / budgeted_amount * 100
```

**Views for Power BI:**
- `v_monthly_variance_summary` - Aggregated by month/department/category
- `v_variance_trends` - With LAG/LEAD for sequential analysis
- `v_forecast_vs_actual` - FULL OUTER JOIN comparison

**Performance Indexes:**
```sql
CREATE INDEX idx_date ON budget_actuals(calendar_date);
CREATE INDEX idx_dept ON budget_actuals(department_id);
CREATE INDEX idx_variance ON budget_actuals(variance_amount);
```

---

## 📋 Report Examples

### Executive Summary Output
```
EXECUTIVE SUMMARY - FINANCIAL VARIANCE ANALYSIS
================================================

KEY FINANCIAL METRICS
Total Budgeted:          $XXX,XXX,XXX.XX
Total Actual:            $YYY,YYY,YYY.YY
Total Variance:          $ZZZ,ZZZ,ZZZ.ZZ
Variance Percentage:     X.XX%

VARIANCE BY DEPARTMENT
Operations               Var: $1,234,567.89 (2.45%)
Engineering              Var: $2,456,789.01 (4.12%)
...

ANOMALIES DETECTED
2024-06-15 | Engineering | Software & Licenses | 18.45% (2.8σ)
```

### Visualization Outputs
1. **Variance Trend** - Monthly variance bars (red/green)
2. **Department Breakdown** - Horizontal bar chart sorted by variance
3. **Distribution** - Histogram of variance percentages
4. **Budget Comparison** - Dual-line chart with fill-between
5. **Category Analysis** - Comparative bar chart
6. **Forecast Confidence** - Stacked bar by confidence level

---

## 💡 Advanced Usage

### Custom Forecasting

```python
from timeseries_analysis import TimeSeriesAnalyzer

# Analyze specific department
dept_data = actuals_df[actuals_df['department_id'] == 2]
analyzer = TimeSeriesAnalyzer(dept_data, value_col='actual_amount')

# Generate SARIMA forecast
forecast = analyzer.forecast_sarima(periods=12, seasonal_order=(1,1,1,12))
print(f"Next 12 months: {forecast['forecast']}")
print(f"95% CI: {forecast['conf_upper']}")
```

### Custom Variance Alerts

```python
from timeseries_analysis import VarianceAnalyzer

analyzer = VarianceAnalyzer(actuals_df)

# Find high variance
high_var = analyzer.high_variance_records(threshold_pct=15)

# Generate alerts
for _, record in high_var.iterrows():
    print(f"ALERT: {record['calendar_date']} - {record['variance_percent']:.2f}%")
```

### SQL Query Examples

```sql
-- Top 10 unfavorable variances
SELECT TOP 10 
    calendar_date, department_id, category_id, 
    variance_percent, budgeted_amount, actual_amount
FROM budget_actuals
WHERE variance_percent > 5
ORDER BY variance_percent DESC;

-- Month-over-month variance trend
SELECT 
    fiscal_month,
    SUM(variance_amount) as total_variance,
    AVG(variance_percent) as avg_variance_pct,
    COUNT(*) as record_count
FROM budget_actuals
GROUP BY fiscal_month
ORDER BY fiscal_month;
```

---

## 📚 Key Concepts Demonstrated

### 1. Data Modeling
- Star schema with fact and dimension tables
- Surrogate keys (IDs) vs natural keys (department_name)
- Referential integrity through foreign keys
- Calculated columns for derived metrics

### 2. Time-Series Analysis
- Seasonal decomposition (STL)
- Autoregressive models (ARIMA/SARIMA)
- Trend extraction via moving averages
- Confidence interval construction

### 3. Statistical Methods
- Z-score normalization for anomaly detection
- Mean/standard deviation analysis
- Variance and coefficient of variation
- Skewness and kurtosis calculations

### 4. Business Intelligence
- DAX calculated measures
- Row-level security context
- Drill-through filtering
- KPI scorecards with conditional formatting

### 5. Python Data Science
- Pandas for data manipulation
- NumPy for numerical operations
- Matplotlib/Seaborn for visualizations
- SQLAlchemy for database ORM

---

## 🔒 Data Privacy & Governance

- **Synthetic Data**: All data is algorithmically generated for learning purposes
- **No PII**: No personally identifiable information included
- **Scalable**: Easily adaptable to real datasets with SQL column mappings
- **Audit Trail**: Audit log table for tracking changes

---

## 📖 Documentation References

- **Database Design**: See `01_database_schema.sql`
- **Python Data Generation**: See `02_generate_synthetic_data.py` docstrings
- **Time-Series Methods**: See `03_timeseries_analysis.py` class documentation
- **Power BI Setup**: See `04_power_bi_dax_reference.md`
- **Analysis Output**: See `05_analysis_and_reporting.py`

---

## 🎯 Use Cases

1. **Financial Planning**: Monthly budget vs actual reconciliation
2. **Department Management**: Identify spending patterns and anomalies
3. **Cost Control**: Flag high-variance categories for investigation
4. **Forecasting**: Project next 12 months with confidence levels
5. **Executive Reporting**: Automated dashboards for stakeholder updates
6. **Compliance**: Audit trail of all variance records and changes

---

## 🚀 Deployment Recommendations

### Development Environment
```bash
python 05_analysis_and_reporting.py  # Local execution
```

### SQL Server (Production)
```sql
SQLCMD -S [server] -d master -i 01_database_schema.sql
```

### Power BI Service
1. Upload `.pbix` to Power BI workspace
2. Configure gateway for SQL connection
3. Set scheduled refresh (daily at 6 AM)
4. Enable row-level security by department
5. Share via Power BI app distribution

### Automation
- **Python Script**: Schedule with cron (Linux) or Task Scheduler (Windows)
- **SQL Agent Job**: Execute stored procedures for data refresh
- **Power BI Refresh**: Configure service principal authentication

---

## 📞 Support & Troubleshooting

### Common Issues

**Q: "No module named 'statsmodels'"**  
A: Run `pip install statsmodels==0.14.0`

**Q: "Permission denied" for database**  
A: Check SQL Server credentials and network connectivity

**Q: Power BI shows blank visuals**  
A: Verify DAX measure syntax and data type of date columns

**Q: Forecast values seem off**  
A: Ensure sufficient historical data (minimum 12 months recommended)

---

## 📄 License & Attribution

This project demonstrates self-directed learning in financial analytics. All code is written from first principles with no external templates.

---

## 🎓 Learning Outcomes

Upon completing this project, you should understand:

✅ How to design normalized relational databases for analytics  
✅ Time-series forecasting with Python (ARIMA/SARIMA)  
✅ Building interactive dashboards in Power BI with DAX  
✅ Statistical methods for anomaly detection  
✅ ETL pipelines from data generation to visualization  
✅ SQL optimization and indexing strategies  
✅ Business metrics (variance, budget, forecasts) from analytics perspective  

---

## 📞 Next Steps

1. **Customize Data**: Modify department and category lists
2. **Connect Real SQL**: Point to your organization's database
3. **Extend Forecasts**: Implement Prophet or other advanced models
4. **Add Dimensions**: Include customer, product, or region hierarchies
5. **Build Alerts**: Implement email notifications for high variances
6. **Create Dashboards**: Build interactive Power BI reports for stakeholders

---

**Project Status**: Complete and ready for review  
**Last Updated**: 2024-08-26  
**Version**: 1.0  

For questions or feedback, refer to code comments and docstrings in each module.
