import os
from sqlalchemy import create_engine

engine = create_engine(os.getenv("DB_URL", "postgresql+psycopg2://churn:churn@localhost:5433/churn"))
