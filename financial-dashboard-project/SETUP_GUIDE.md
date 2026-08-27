# Setup & Configuration Guide

## Prerequisites

- **Python 3.8+** (Tested with 3.9, 3.10, 3.11)
- **Power BI Desktop** (Latest version) - Optional for visualization layer
- **SQL Server** (Optional) - For production deployment; SQLite included for development

---

## Step 1: Environment Setup (5 minutes)

### Windows
```powershell
# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### macOS / Linux
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## Step 2: Generate Synthetic Data (2 minutes)

```bash
python 02_generate_synthetic_data.py
```

**Expected Output:**
```
Generating synthetic financial data...
✓ Generated 5 departments
✓ Generated 6 budget categories
✓ Generated 1716 actual records (33 months × departments/categories)
✓ Generated 588 forecast records

Exporting to SQLite: financial_data.db
✓ Exported departments: 5 rows
✓ Exported categories: 6 rows
✓ Exported budget_actuals: 1716 rows
✓ Exported budget_forecasts: 588 rows

Exporting to CSV: ./data/
✓ Exported departments: ./data/departments.csv
✓ Exported categories: ./data/budget_categories.csv
✓ Exported budget_actuals: ./data/budget_actuals.csv
✓ Exported budget_forecasts: ./data/budget_forecasts.csv
```

---

## Step 3: Run Analysis & Generate Reports (1 minute)

```bash
python 05_analysis_and_reporting.py
```

**Expected Output:**
```
========================================
FINANCIAL VARIANCE & TIME-SERIES ANALYSIS ENGINE
========================================

✓ Data loaded successfully
  - Actuals: 1716 records
  - Forecasts: 588 records

Generating analysis reports...

[EXECUTIVE SUMMARY OUTPUT]

Generating visualizations...
  ✓ Saved: 01_variance_trend.png
  ✓ Saved: 02_variance_by_department.png
  ✓ Saved: 03_variance_distribution.png
  ✓ Saved: 04_budget_vs_actual.png
  ✓ Saved: 05_variance_by_category.png
  ✓ Saved: 06_forecast_confidence.png

✓ All visualizations generated successfully

========================================
Analysis complete! Check output files:
  - financial_analysis_report.txt
  - visualizations/ (directory with PNG charts)
========================================
```

---

## Step 4: Connect Power BI (10-15 minutes)

### Option A: CSV Import (Easiest - Development)

1. **Open Power BI Desktop**
2. **Get Data** → **CSV**
3. Navigate to `data/` folder
4. Select and load all 4 CSV files:
   - departments.csv
   - budget_categories.csv
   - budget_actuals.csv
   - budget_forecasts.csv
5. In **Data Model View**, create relationships:
   - departments.department_id → budget_actuals.department_id
   - budget_categories.category_id → budget_actuals.category_id
   - departments.department_id → budget_forecasts.department_id
   - budget_categories.category_id → budget_forecasts.category_id

### Option B: SQL Server Connection (Production)

1. **Create Database**: Run `01_database_schema.sql` on SQL Server
2. **Import Data**: Use SQL IMPORT WIZARD or:
   ```sql
   BULK INSERT departments FROM '[path]\departments.csv' 
   WITH (FORMAT='CSV', FIRSTROW=2)
   ```
3. **In Power BI Desktop**:
   - **Get Data** → **SQL Server**
   - Enter: `Server=[hostname]; Database=financial_dashboard`
   - Select tables and create relationships (same as above)

### Option C: Direct Python Connection (Advanced)

```python
import pyodbc
import pandas as pd

# Connect to SQL Server
conn_str = 'Driver={ODBC Driver 17 for SQL Server};Server=[server];Database=[db];UID=[user];PWD=[pwd]'
conn = pyodbc.connect(conn_str)

# Load data
actuals = pd.read_sql_query("SELECT * FROM budget_actuals", conn)
forecasts = pd.read_sql_query("SELECT * FROM budget_forecasts", conn)
```

---

## Step 5: Build Dashboard in Power BI

### Create Relationships (Data Model)

1. Go to **Model** view
2. Create relationships:

| Table 1 | Column 1 | Table 2 | Column 2 |
|---------|----------|---------|----------|
| departments | department_id | budget_actuals | department_id |
| budget_categories | category_id | budget_actuals | category_id |
| departments | department_id | budget_forecasts | department_id |
| budget_categories | category_id | budget_forecasts | category_id |

### Add Measures (DAX Calculations)

In Power BI, go to **Modeling** → **New Measure**:

```dax
Total Budgeted = SUMX('budget_actuals', 'budget_actuals'[budgeted_amount])
Total Actual = SUMX('budget_actuals', 'budget_actuals'[actual_amount])
Total Variance = [Total Actual] - [Total Budgeted]
Variance Percentage = DIVIDE([Total Variance], [Total Budgeted], 0) * 100
```

### Create Dashboard Pages

See `04_power_bi_dax_reference.md` for complete DAX reference and page layouts.

**Quick Start - 5 Charts**:
1. **KPI Cards** (3): Total Budgeted, Total Actual, Total Variance
2. **Variance Trend** (Line Chart): By calendar_date
3. **By Department** (Bar Chart): Sum of variance_amount
4. **By Category** (Bar Chart): Sum of variance_amount
5. **Distribution** (Histogram): variance_percent

---

## Step 6: Verify Installation

### Test Python Setup
```bash
# Test imports
python -c "import pandas; import numpy; import matplotlib; print('✓ All libraries loaded')"

# Test data generation
python 02_generate_synthetic_data.py

# Test analysis
python 05_analysis_and_reporting.py
```

### Test Files Created
```bash
ls -la
# Should see:
# - financial_data.db (6-8 MB)
# - data/ (directory with 4 CSVs)
# - visualizations/ (directory with 6 PNGs)
# - financial_analysis_report.txt
```

### Test SQL (if using SQL Server)
```sql
USE financial_dashboard;
SELECT COUNT(*) FROM budget_actuals;
SELECT * FROM v_monthly_variance_summary LIMIT 10;
```

---

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'pandas'"

**Solution:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Issue: "SQLite database is locked"

**Solution:**
```bash
# Close all Python processes
# Delete financial_data.db
# Regenerate
python 02_generate_synthetic_data.py
```

### Issue: Power BI shows empty visuals

**Solutions:**
1. Check data types (Date columns must be "Date" type)
2. Verify relationships are created
3. Refresh data: **Home** → **Refresh**
4. Check DAX measure syntax

### Issue: SQL Server connection fails

**Solution:**
```bash
# Test connection
python -c "import pyodbc; pyodbc.connect('Driver={ODBC Driver 17 for SQL Server};Server=[server];Database=[db];UID=[user];PWD=[pwd]')"

# Or use:
sqlcmd -S [server] -U [user] -P [password] -d financial_dashboard -q "SELECT COUNT(*) FROM budget_actuals"
```

### Issue: Forecasts not generating

**Solution:**
- Ensure statsmodels is installed: `pip install statsmodels==0.14.0`
- Check data has at least 12 months
- Review error in console output

---

## Configuration Files

### Database Configuration (SQL)

If using SQL Server, edit connection in Python:

```python
# In 05_analysis_and_reporting.py
engine = create_engine(
    'mssql+pyodbc://[user]:[password]@[server]/financial_dashboard?driver=ODBC+Driver+17+for+SQL+Server'
)
```

### Power BI Configuration

Save settings in Power BI as `.pbix` file for future use:
- **File** → **Save** → Enter filename

### Python Configuration

Environment variables (optional):

```bash
# .env file
DATABASE_URL=sqlite:///financial_data.db
FORECAST_PERIODS=12
CONFIDENCE_LEVEL=0.95
ANOMALY_THRESHOLD=2.5
```

Load in Python:
```python
from dotenv import load_dotenv
load_dotenv()
```

---

## Advanced Setup

### Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "05_analysis_and_reporting.py"]
```

Build and run:
```bash
docker build -t financial-dashboard .
docker run financial-dashboard
```

### Scheduled Execution (Windows Task Scheduler)

1. **Task Scheduler** → **Create Basic Task**
2. **Trigger**: Daily at 6:00 AM
3. **Action**: 
   ```
   Program: C:\path\to\python.exe
   Arguments: 05_analysis_and_reporting.py
   Start in: C:\path\to\project
   ```

### Scheduled Execution (Linux Cron)

Edit crontab:
```bash
crontab -e
```

Add:
```
0 6 * * * cd /path/to/project && python 05_analysis_and_reporting.py >> logs.txt 2>&1
```

---

## Performance Optimization

### For Large Datasets

1. **SQL Indexes** (already in schema)
2. **Power BI Aggregation Tables**
3. **Import vs DirectQuery**
   - Use **Import** for < 1GB data (faster)
   - Use **DirectQuery** for > 1GB data

### Memory Management

```python
# Load only necessary columns
actuals = pd.read_sql_query(
    "SELECT calendar_date, department_id, variance_amount FROM budget_actuals",
    conn
)
```

### Query Optimization

```sql
-- Add composite indexes
CREATE INDEX idx_dept_date ON budget_actuals(department_id, calendar_date);
CREATE INDEX idx_var_date ON budget_actuals(variance_amount, calendar_date DESC);
```

---

## Next Steps

1. ✅ Complete all 6 setup steps above
2. 📊 Open Power BI and create first dashboard
3. 📈 Customize data with your own department/category names
4. 🔄 Set up automated refresh schedule
5. 📧 Configure email alerts for high variances
6. 👥 Share dashboard with stakeholders

---

## Support Resources

- **Python Docs**: https://docs.python.org/3/
- **Pandas Guide**: https://pandas.pydata.org/docs/
- **Power BI Docs**: https://docs.microsoft.com/power-bi/
- **SQL Server Docs**: https://docs.microsoft.com/sql/
- **DAX Reference**: https://dax.guide/

---

**Setup Time**: ~30 minutes total  
**Difficulty**: Beginner to Intermediate  
**Next Review**: After initial dashboard creation
