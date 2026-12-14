DROP TABLE IF EXISTS predictions, model_metrics, customers_json, contracts, services, customers;

CREATE TABLE customers (
  customer_id TEXT PRIMARY KEY,
  gender TEXT NOT NULL,
  senior_citizen SMALLINT NOT NULL,
  partner TEXT, dependents TEXT,
  churn TEXT NOT NULL
);
CREATE TABLE services (
  customer_id TEXT PRIMARY KEY REFERENCES customers,
  phone_service TEXT, multiple_lines TEXT, internet_service TEXT,
  online_security TEXT, online_backup TEXT, device_protection TEXT,
  tech_support TEXT, streaming_tv TEXT, streaming_movies TEXT
);
CREATE TABLE contracts (
  customer_id TEXT PRIMARY KEY REFERENCES customers,
  tenure INT, contract TEXT, paperless_billing TEXT, payment_method TEXT,
  monthly_charges NUMERIC(8,2), total_charges NUMERIC(10,2)
);
-- same data as documents, to compare data structures
CREATE TABLE customers_json (customer_id TEXT PRIMARY KEY, doc JSONB NOT NULL);
CREATE TABLE predictions (
  id SERIAL PRIMARY KEY,
  customer_id TEXT REFERENCES customers,
  model_name TEXT, churn_probability REAL, predicted_churn BOOLEAN,
  is_test BOOLEAN, created_at TIMESTAMPTZ DEFAULT now()
);
CREATE INDEX idx_pred_prob ON predictions (churn_probability DESC);
CREATE TABLE model_metrics (
  model_name TEXT, accuracy REAL, precision_score REAL, recall REAL, f1 REAL,
  train_seconds REAL, created_at TIMESTAMPTZ DEFAULT now()
);
