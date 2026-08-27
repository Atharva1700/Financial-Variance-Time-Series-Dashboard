-- Financial Variance & Time-Series Dashboard
-- Database Schema for Cost Analysis and Budget Forecasting

-- Create database
CREATE DATABASE IF NOT EXISTS financial_dashboard;
USE financial_dashboard;

-- 1. Department Master Table
CREATE TABLE departments (
    department_id INT PRIMARY KEY AUTO_INCREMENT,
    department_name VARCHAR(100) NOT NULL UNIQUE,
    cost_center VARCHAR(50) NOT NULL,
    budget_owner VARCHAR(100),
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Budget Categories
CREATE TABLE budget_categories (
    category_id INT PRIMARY KEY AUTO_INCREMENT,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    category_type VARCHAR(50),
    description TEXT
);

-- 3. Historical Budget Data (Monthly)
CREATE TABLE budget_actuals (
    record_id INT PRIMARY KEY AUTO_INCREMENT,
    department_id INT NOT NULL,
    category_id INT NOT NULL,
    fiscal_year INT NOT NULL,
    fiscal_month INT NOT NULL,
    calendar_date DATE NOT NULL,
    budgeted_amount DECIMAL(15,2) NOT NULL,
    actual_amount DECIMAL(15,2) NOT NULL,
    variance_amount DECIMAL(15,2) GENERATED ALWAYS AS (actual_amount - budgeted_amount) STORED,
    variance_percent DECIMAL(10,2) GENERATED ALWAYS AS (
        CASE 
            WHEN budgeted_amount != 0 THEN ((actual_amount - budgeted_amount) / budgeted_amount * 100)
            ELSE 0
        END
    ) STORED,
    status VARCHAR(50),
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(department_id),
    FOREIGN KEY (category_id) REFERENCES budget_categories(category_id),
    UNIQUE KEY unique_record (department_id, category_id, fiscal_year, fiscal_month),
    INDEX idx_date (calendar_date),
    INDEX idx_department (department_id),
    INDEX idx_variance (variance_amount)
);

-- 4. Forecasted Budget Data
CREATE TABLE budget_forecasts (
    forecast_id INT PRIMARY KEY AUTO_INCREMENT,
    department_id INT NOT NULL,
    category_id INT NOT NULL,
    fiscal_year INT NOT NULL,
    fiscal_month INT NOT NULL,
    forecast_date DATE NOT NULL,
    forecast_amount DECIMAL(15,2) NOT NULL,
    confidence_level VARCHAR(50),
    model_type VARCHAR(50),
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(department_id),
    FOREIGN KEY (category_id) REFERENCES budget_categories(category_id),
    INDEX idx_forecast_date (forecast_date),
    INDEX idx_model_type (model_type)
);

-- 5. Variance Thresholds & Alerts
CREATE TABLE variance_thresholds (
    threshold_id INT PRIMARY KEY AUTO_INCREMENT,
    department_id INT,
    category_id INT,
    variance_threshold_percent DECIMAL(5,2),
    alert_level VARCHAR(50),
    is_active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (department_id) REFERENCES departments(department_id),
    FOREIGN KEY (category_id) REFERENCES budget_categories(category_id)
);

-- 6. Audit Log for Data Changes
CREATE TABLE audit_log (
    audit_id INT PRIMARY KEY AUTO_INCREMENT,
    table_name VARCHAR(100),
    record_id INT,
    operation VARCHAR(50),
    old_value VARCHAR(500),
    new_value VARCHAR(500),
    changed_by VARCHAR(100),
    changed_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_changed_date (changed_date)
);

-- Create Indexes for Performance
CREATE INDEX idx_budget_actuals_year_month ON budget_actuals(fiscal_year, fiscal_month);
CREATE INDEX idx_budget_actuals_category ON budget_actuals(category_id);
CREATE INDEX idx_forecasts_year_month ON budget_forecasts(fiscal_year, fiscal_month);

-- Views for Power BI
-- 1. Monthly Variance Summary
CREATE VIEW v_monthly_variance_summary AS
SELECT 
    ba.calendar_date,
    ba.fiscal_year,
    ba.fiscal_month,
    d.department_id,
    d.department_name,
    d.cost_center,
    bc.category_id,
    bc.category_name,
    SUM(ba.budgeted_amount) as total_budgeted,
    SUM(ba.actual_amount) as total_actual,
    SUM(ba.variance_amount) as total_variance,
    ROUND(AVG(ba.variance_percent), 2) as avg_variance_percent,
    COUNT(*) as record_count
FROM budget_actuals ba
JOIN departments d ON ba.department_id = d.department_id
JOIN budget_categories bc ON ba.category_id = bc.category_id
GROUP BY ba.calendar_date, ba.fiscal_year, ba.fiscal_month, d.department_id, bc.category_id;

-- 2. Trend Analysis View
CREATE VIEW v_variance_trends AS
SELECT 
    ba.calendar_date,
    ba.fiscal_year,
    ba.fiscal_month,
    d.department_name,
    bc.category_name,
    ba.actual_amount,
    ba.budgeted_amount,
    ba.variance_amount,
    ba.variance_percent,
    LAG(ba.actual_amount) OVER (
        PARTITION BY ba.department_id, ba.category_id 
        ORDER BY ba.calendar_date
    ) as previous_month_actual,
    LEAD(ba.actual_amount) OVER (
        PARTITION BY ba.department_id, ba.category_id 
        ORDER BY ba.calendar_date
    ) as next_month_actual
FROM budget_actuals ba
JOIN departments d ON ba.department_id = d.department_id
JOIN budget_categories bc ON ba.category_id = bc.category_id;

-- 3. Forecast vs Actual Comparison
CREATE VIEW v_forecast_vs_actual AS
SELECT 
    COALESCE(ba.calendar_date, DATE_ADD(bf.forecast_date, INTERVAL 0 DAY)) as period_date,
    COALESCE(ba.department_id, bf.department_id) as department_id,
    COALESCE(ba.category_id, bf.category_id) as category_id,
    ba.actual_amount,
    bf.forecast_amount,
    ba.actual_amount - bf.forecast_amount as forecast_variance,
    bf.confidence_level,
    bf.model_type
FROM budget_actuals ba
FULL OUTER JOIN budget_forecasts bf 
    ON ba.department_id = bf.department_id 
    AND ba.category_id = bf.category_id 
    AND ba.calendar_date = bf.forecast_date
WHERE ba.calendar_date IS NOT NULL OR bf.forecast_date IS NOT NULL;
