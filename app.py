import pandas as pd
import streamlit as st
from sqlalchemy import text
from db import engine

st.title("Customer Churn Prediction")
st.subheader("Model performance (test data)")
st.dataframe(pd.read_sql("SELECT * FROM model_metrics", engine))

st.subheader("Highest-risk customers")
limit = st.slider("Number of records", 10, 200, 25)
st.dataframe(pd.read_sql(text("""
    SELECT p.customer_id, ROUND(p.churn_probability::numeric, 3) AS risk,
           c.contract, c.tenure, c.monthly_charges
    FROM predictions p JOIN contracts c USING (customer_id)
    JOIN customers cu USING (customer_id)
    WHERE cu.churn = 'No'
    ORDER BY p.churn_probability DESC LIMIT :n"""), engine, params={"n": limit}))
