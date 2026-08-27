# Power BI Dashboard Configuration
## Financial Variance & Time-Series Analysis

---

## Data Source Connection

### SQL Connection String
```
Server=[your-sql-server];Database=financial_dashboard;User Id=[username];Password=[password];
```

### Connection Steps in Power BI Desktop
1. **Get Data** → **SQL Server Database**
2. Enter Server name and Database name
3. Select **Import** (for better performance with Power BI)
4. Choose tables:
   - `departments`
   - `budget_categories`
   - `budget_actuals`
   - `budget_forecasts`
5. Click **Load**

---

## Data Model & Relationships

### Table Relationships
```
Departments (1) ─→ (Many) Budget_Actuals
Departments (1) ─→ (Many) Budget_Forecasts
Budget_Categories (1) ─→ (Many) Budget_Actuals
Budget_Categories (1) ─→ (Many) Budget_Forecasts
```

### Recommended Primary Keys
- `departments.department_id`
- `budget_categories.category_id`
- `budget_actuals.record_id`
- `budget_forecasts.forecast_id`

---

## DAX Calculations

### Key Measures

#### 1. Total Budgeted
```dax
Total Budgeted = SUMX(
    'budget_actuals',
    'budget_actuals'[budgeted_amount]
)
```

#### 2. Total Actual
```dax
Total Actual = SUMX(
    'budget_actuals',
    'budget_actuals'[actual_amount]
)
```

#### 3. Total Variance
```dax
Total Variance = 
    [Total Actual] - [Total Budgeted]
```

#### 4. Variance Percentage
```dax
Variance Percentage = 
    IF(
        [Total Budgeted] = 0,
        0,
        DIVIDE([Total Variance], [Total Budgeted], 0) * 100
    )
```

#### 5. Unfavorable Variance Count
```dax
Unfavorable Variance Count = 
    CALCULATE(
        COUNTA('budget_actuals'[record_id]),
        FILTER(
            'budget_actuals',
            'budget_actuals'[variance_percent] > 5
        )
    )
```

#### 6. Month-over-Month Variance Change
```dax
MoM Variance Change = 
    VAR CurrentVariance = [Total Variance]
    VAR PreviousVariance = 
        CALCULATE(
            [Total Variance],
            DATEADD('budget_actuals'[calendar_date], -1, MONTH)
        )
    RETURN
        IF(
            PreviousVariance = 0,
            0,
            DIVIDE(
                (CurrentVariance - PreviousVariance),
                PreviousVariance,
                0
            ) * 100
        )
```

#### 7. High Variance Alerts
```dax
High Variance Alert = 
    IF(
        ABS([Variance Percentage]) > 10,
        "⚠️ High",
        IF(
            ABS([Variance Percentage]) > 5,
            "⚡ Medium",
            "✓ Normal"
        )
    )
```

#### 8. Forecast vs Actual Difference
```dax
Forecast Variance = 
    SUMX(
        'budget_forecasts',
        'budget_forecasts'[forecast_amount]
    ) - [Total Actual]
```

#### 9. Average Confidence Score
```dax
Avg Confidence Score = 
    CALCULATE(
        AVERAGE(
            IF(
                'budget_forecasts'[confidence_level] = "High", 3,
                IF(
                    'budget_forecasts'[confidence_level] = "Medium", 2, 1
                )
            )
        )
    )
```

#### 10. YTD Variance
```dax
YTD Variance = 
    CALCULATE(
        [Total Variance],
        DATESYTD('budget_actuals'[calendar_date])
    )
```

---

## Report Pages

### Page 1: Executive Overview
**Visuals:**
- Key Performance Indicators (Card)
  - Total Budgeted
  - Total Actual
  - Total Variance
  - Variance %

- Variance Trend (Line Chart)
  - X-Axis: calendar_date
  - Y-Axis: variance_amount
  - Legend: department_name

- Department Performance (Matrix/Table)
  - Rows: department_name
  - Columns: budgeted_amount, actual_amount, variance_amount, variance_percent

### Page 2: Detailed Variance Analysis
**Visuals:**
- Variance by Department (Clustered Bar Chart)
  - Axis: department_name
  - Values: variance_amount (split by unfavorable/favorable)

- Variance by Category (Clustered Bar Chart)
  - Axis: category_name
  - Values: variance_amount

- Top High-Variance Records (Table)
  - Columns: department_name, category_name, calendar_date, variance_percent
  - Filter: Only records where |variance_percent| > 10

- Variance % Distribution (Histogram/Scatter)
  - Values: variance_percent

### Page 3: Trend Analysis
**Visuals:**
- Monthly Trend (Multi-line Chart)
  - X-Axis: calendar_date
  - Y-Axis: budgeted_amount, actual_amount (dual axis)
  - Legend: Department names

- 12-Month Moving Average (Line Chart)
  - Trend line of actual spending

- Year-over-Year Comparison (Clustered Column + Line Combo)
  - Columns: actual_amount by month
  - Line: Same month previous year

- Seasonality Pattern (Scatter)
  - Month vs Average Variance %

### Page 4: Forecast & Projections
**Visuals:**
- Forecast vs Actual (Line Chart)
  - calendar_date on X-Axis
  - forecast_amount and actual_amount as separate lines
  - Add forecast period markers

- Confidence Level Distribution (Pie Chart)
  - Values by confidence_level

- Department Forecast Summary (Table)
  - Rows: department_name
  - Columns: average forecast_amount, confidence levels

- Forecast Accuracy Metrics (Card)
  - Model Type
  - Number of Forecasts
  - Confidence Levels

### Page 5: Dashboard Controls
**Elements:**
- Slicers
  - Department (dropdown)
  - Category (dropdown)
  - Date Range (date picker)
  - Confidence Level (multi-select)

---

## Color Scheme & Formatting

### Conditional Formatting Rules

#### Variance % Colors
- **Dark Red**: > 15% (Unfavorable)
- **Red**: 5% to 15%
- **Yellow**: -5% to 5% (Neutral)
- **Light Green**: -15% to -5% (Favorable)
- **Dark Green**: < -15% (Highly Favorable)

#### Alert Status Indicators
- **Red**: Variance > 15%
- **Orange**: Variance 5-15%
- **Green**: Variance < 5%

---

## Performance Optimization

### Aggregation Best Practices
1. **Pre-aggregate** in SQL views rather than Power BI
2. **Hide inactive** columns in Power BI model
3. **Set data types** correctly in Power Query
4. **Use Import mode** for better query performance
5. **Create aggregation tables** for summary-level analysis

### Query Optimization
```sql
-- Recommended indexed columns for SQL
CREATE INDEX idx_date ON budget_actuals(calendar_date);
CREATE INDEX idx_dept ON budget_actuals(department_id);
CREATE INDEX idx_cat ON budget_actuals(category_id);
CREATE INDEX idx_variance ON budget_actuals(variance_amount);
```

---

## Refresh Schedule

### Recommended Refresh Frequency
- **Daily**: Refresh at 6:00 AM (before business hours)
- **Weekly**: Full refresh on Monday
- **Monthly**: End-of-month reconciliation refresh

### Power BI Service Schedule
1. Go to **Settings** → **Datasets**
2. Select your dataset
3. Enable **Scheduled Refresh**
4. Set frequency to **Daily** (6:00 AM)
5. Configure Gateway credentials if needed

---

## Interactive Features

### Bookmarks for Navigation
1. Create bookmarks for each scenario:
   - "Unfavorable Variance Focus"
   - "Department Deep Dive"
   - "Forecast Analysis"

2. Add bookmark buttons for one-click navigation

### Drill-Through Pages
- From Department summary → Department Detail page
- From Category summary → Category Detail page
- Filter context automatically applied

### Q&A (Natural Language)
Enable Q&A feature with suggested questions:
- "What is the total variance by department?"
- "Which categories have high variance?"
- "Show me the forecast trend for next quarter"

---

## Sample Dashboard Queries

### Top 10 Highest Variance Records
```dax
Top 10 Variance = 
    TOPN(
        10,
        VALUES('budget_actuals'[record_id]),
        [Total Variance],
        DESC
    )
```

### Departments with Improving Trends
```dax
Improving Trend = 
    IF(
        [MoM Variance Change] < -5,
        "Improving ↓",
        IF(
            [MoM Variance Change] > 5,
            "Declining ↑",
            "Stable →"
        )
    )
```

---

## Troubleshooting

### Common Issues

**Issue**: Slow dashboard performance
- **Solution**: Move to Import mode, reduce granularity, use aggregation tables

**Issue**: Blank values in variance_percent
- **Solution**: Add DIVIDE with error handling to DAX measures

**Issue**: Date filters not working
- **Solution**: Ensure calendar_date column is set to Date data type

**Issue**: Forecast values showing as NULL
- **Solution**: Check forecast_date alignment with actual_amount dates

---

## Export & Sharing

### Recommended Export Formats
- **PDF**: Executive summaries
- **PowerPoint**: Presentation slides with embedded visuals
- **Excel**: Detailed data exports
- **CSV**: Data warehouse uploads

### Access Control
- Share specific reports by role (Finance, Managers, Executives)
- Use Row-Level Security (RLS) by department
- Set refresh permissions appropriately

---

## Additional Resources

### DAX Learning
- Microsoft DAX Function Reference: https://dax.guide/
- DAX Patterns: https://www.daxpatterns.com/

### Power BI Best Practices
- Power BI Documentation: https://docs.microsoft.com/power-bi/
- Performance Tuning Guide: https://radacad.com/

### SQL Optimization
- Query Performance Tuning: https://docs.microsoft.com/sql/relational-databases/query-processing-architecture-guide
