import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib

def train_and_save_model():
    print("Loading data...")
    df = pd.read_csv('traffic_data.csv')
    
    # Feature Engineering
    print("Engineering features...")
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['hour'] = df['timestamp'].dt.hour
    df['day_of_week'] = df['timestamp'].dt.dayofweek
    df['month_num'] = df['timestamp'].dt.month
    
    # We will use Hour, Day, Month, Lat, Lon as predictors
    X = df[['hour', 'day_of_week', 'month_num', 'latitude', 'longitude']]
    y = df['risk_level']
    
    # Map risk levels to integers
    risk_mapping = {'Low': 0, 'Medium': 1, 'High': 2}
    y_encoded = y.map(risk_mapping)
    
    X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42)
    
    print("Training Random Forest...")
    rf_model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
    rf_model.fit(X_train, y_train)
    
    print("Evaluating Model...")
    y_pred = rf_model.predict(X_test)
    print(classification_report(y_test, y_pred, target_names=['Low', 'Medium', 'High']))
    
    # Save Model
    print("Saving model to file...")
    joblib.dump(rf_model, 'traffic_risk_model.pkl')
    joblib.dump({v:k for k,v in risk_mapping.items()}, 'risk_mapping.pkl')
    print("Done!")

if __name__ == "__main__":
    train_and_save_model()
