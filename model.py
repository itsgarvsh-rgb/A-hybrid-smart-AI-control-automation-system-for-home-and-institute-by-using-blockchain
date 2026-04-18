import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression

df = pd.read_csv("data.csv")

# Prediction Model
X = df[['hour']]
y = df['usage']

reg_model = LinearRegression()
reg_model.fit(X, y)

# Anomaly Model
anomaly_model = IsolationForest(contamination=0.1)
anomaly_model.fit(df)

def predict_usage(hour):
    return reg_model.predict([[hour]])[0]

def detect_anomaly(hour):
    result = anomaly_model.predict([[hour, 1]])
    return "Anomaly" if result[0] == -1 else "Normal"