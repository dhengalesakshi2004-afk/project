import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

def generate_mock_traffic_data(num_records=5000):
    # Base coordinates for Pune, India
    base_lat = 18.5204
    base_lon = 73.8567
    
    records = []
    
    for _ in range(num_records):
        # Scatter across Pune city area
        lat = base_lat + random.uniform(-0.1, 0.1)
        lon = base_lon + random.uniform(-0.1, 0.1)
        
        # Random time within the last 12 months for monthly analytics
        days_ago = random.randint(0, 365)
        hour = random.randint(0, 23)
        minute = random.randint(0, 59)
        timestamp = datetime.now() - timedelta(days=days_ago, hours=hour, minutes=minute)
        
        # Risk factors
        risk_score = 0
        
        # Time-based risk
        if hour >= 22 or hour <= 4:
            risk_score += random.uniform(2, 5) # Night time is riskier
        elif 9 <= hour <= 11 or 17 <= hour <= 20: 
            risk_score += random.uniform(1.5, 4) # Peak traffic hours in India
            
        # Sparsity/Location bias (e.g., Hingewadi IT park area)
        if lat > base_lat and lon < base_lon:
            reporting_rate = 0.9 
            risk_score += random.uniform(1, 3) 
        else:
            reporting_rate = 0.4
        
        risk_score += random.uniform(0, 2)
        risk_score = min(10, max(0, risk_score))
        
        if risk_score > 7:
            risk_level = 'High'
            # 30% chance a high risk violation is an actual accident
            is_accident = True if random.random() > 0.7 else False
        elif risk_score > 4:
            risk_level = 'Medium'
            is_accident = True if random.random() > 0.95 else False
        else:
            risk_level = 'Low'
            is_accident = False
            
        if reporting_rate < 0.5 and risk_level == 'Low' and random.random() > 0.5:
            continue
            
        # List of generic Pune traffic incidents
        incident_types = ['Signal Jumping', 'Speeding', 'Wrong Way Driving', 'Without Helmet', 'Illegal Parking']
        incident = random.choice(incident_types)
        
        if is_accident:
            incident = 'Severe Traffic Accident'
            
        records.append({
            'timestamp': timestamp,
            'month': timestamp.strftime('%B'),
            'month_num': timestamp.month,
            'latitude': lat,
            'longitude': lon,
            'incident_type': incident,
            'risk_level': risk_level,
            'is_accident': int(is_accident),
            'computed_risk_score': risk_score
        })
        
    df = pd.DataFrame(records)
    print(f"Generated {len(df)} records for Pune.")
    df.to_csv('traffic_data.csv', index=False)
    print("Saved to 'traffic_data.csv'.")

if __name__ == "__main__":
    generate_mock_traffic_data()
