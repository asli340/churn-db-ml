# Churn prediction: PostgreSQL + Machine Learning
Requirements: Docker Desktop, Python 3.11+

    docker compose up -d
    pip install -r requirements.txt
    python load_data.py
    python train.py
    streamlit run app.py

Data: IBM Telco Customer Churn (data/telco.csv).
