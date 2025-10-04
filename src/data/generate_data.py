"""
Synthetic Data Generator for Cybercrime Complaints
Generates realistic synthetic data for the MVP
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from faker import Faker
import json

fake = Faker('en_IN')  # Using Indian locale
np.random.seed(42)
random.seed(42)

# Major Indian cities with their coordinates and ATM density
INDIAN_CITIES = {
    'Mumbai': {'lat': 19.0760, 'lon': 72.8777, 'atm_density': 150},
    'Delhi': {'lat': 28.6139, 'lon': 77.2090, 'atm_density': 140},
    'Bangalore': {'lat': 12.9716, 'lon': 77.5946, 'atm_density': 120},
    'Kolkata': {'lat': 22.5726, 'lon': 88.3639, 'atm_density': 100},
    'Chennai': {'lat': 13.0827, 'lon': 80.2707, 'atm_density': 110},
    'Hyderabad': {'lat': 17.3850, 'lon': 78.4867, 'atm_density': 115},
    'Pune': {'lat': 18.5204, 'lon': 73.8567, 'atm_density': 95},
    'Ahmedabad': {'lat': 23.0225, 'lon': 72.5714, 'atm_density': 85},
    'Noida': {'lat': 28.5355, 'lon': 77.3910, 'atm_density': 90},
    'Gurgaon': {'lat': 28.4595, 'lon': 77.0266, 'atm_density': 100}
}

# Crime types
CRIME_TYPES = [
    'UPI Fraud', 'Credit Card Fraud', 'Debit Card Fraud', 
    'Online Banking Fraud', 'Phishing', 'ATM Skimming',
    'Social Media Fraud', 'Investment Fraud', 'OTP Fraud'
]

def generate_complaint_data(num_records=1000):
    """Generate synthetic complaint data"""
    complaints = []
    
    start_date = datetime.now() - timedelta(days=180)
    
    for i in range(num_records):
        city = random.choice(list(INDIAN_CITIES.keys()))
        city_info = INDIAN_CITIES[city]
        
        # Generate complaint details
        complaint = {
            'complaint_id': f'CC{2024000000 + i}',
            'timestamp': start_date + timedelta(
                days=random.randint(0, 180),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            ),
            'victim_city': city,
            'victim_lat': city_info['lat'] + np.random.normal(0, 0.05),
            'victim_lon': city_info['lon'] + np.random.normal(0, 0.05),
            'crime_type': random.choice(CRIME_TYPES),
            'amount_lost': round(np.random.lognormal(10, 2), 2),  # Log-normal distribution for amounts
            'victim_age': random.randint(18, 75),
            'victim_gender': random.choice(['M', 'F', 'Other']),
            'reporting_delay_hours': random.randint(1, 72),
            'bank_name': random.choice([
                'SBI', 'HDFC', 'ICICI', 'Axis', 'PNB', 
                'Bank of Baroda', 'Canara Bank', 'Kotak'
            ])
        }
        complaints.append(complaint)
    
    return pd.DataFrame(complaints)

def generate_withdrawal_data(complaints_df, withdrawal_rate=0.3):
    """Generate withdrawal data based on complaints"""
    withdrawals = []
    
    # Select subset of complaints that led to withdrawals
    withdrawal_complaints = complaints_df.sample(
        n=int(len(complaints_df) * withdrawal_rate)
    )
    
    for _, complaint in withdrawal_complaints.iterrows():
        num_withdrawals = random.randint(1, 3)  # Multiple withdrawals possible
        
        for j in range(num_withdrawals):
            # Withdrawals typically happen in different city
            withdrawal_city = random.choices(
                list(INDIAN_CITIES.keys()),
                weights=[INDIAN_CITIES[c]['atm_density'] for c in INDIAN_CITIES.keys()]
            )[0]
            
            withdrawal_info = INDIAN_CITIES[withdrawal_city]
            
            withdrawal = {
                'withdrawal_id': f'WD{len(withdrawals)}',
                'complaint_id': complaint['complaint_id'],
                'withdrawal_timestamp': complaint['timestamp'] + timedelta(
                    hours=random.randint(1, 48)  # Within 48 hours
                ),
                'withdrawal_city': withdrawal_city,
                'withdrawal_lat': withdrawal_info['lat'] + np.random.normal(0, 0.02),
                'withdrawal_lon': withdrawal_info['lon'] + np.random.normal(0, 0.02),
                'amount': min(
                    complaint['amount_lost'] / num_withdrawals,
                    random.choice([10000, 20000, 25000, 40000])  # ATM limits
                ),
                'atm_id': f'ATM_{withdrawal_city}_{random.randint(1, 100)}'
            }
            withdrawals.append(withdrawal)
    
    return pd.DataFrame(withdrawals)

def generate_atm_locations():
    """Generate ATM location data"""
    atms = []
    
    for city, info in INDIAN_CITIES.items():
        for i in range(info['atm_density']):
            atm = {
                'atm_id': f'ATM_{city}_{i+1}',
                'city': city,
                'lat': info['lat'] + np.random.normal(0, 0.03),
                'lon': info['lon'] + np.random.normal(0, 0.03),
                'bank': random.choice([
                    'SBI', 'HDFC', 'ICICI', 'Axis', 'PNB', 
                    'Bank of Baroda', 'Canara Bank', 'Kotak'
                ]),
                'type': random.choice(['Onsite', 'Offsite', 'Mall', 'Metro Station']),
                'daily_avg_transactions': random.randint(50, 500)
            }
            atms.append(atm)
    
    return pd.DataFrame(atms)

def save_data():
    """Generate and save all datasets"""
    print("Generating synthetic cybercrime data...")
    
    # Generate data
    complaints = generate_complaint_data(2000)
    withdrawals = generate_withdrawal_data(complaints, withdrawal_rate=0.35)
    atms = generate_atm_locations()
    
    # Save to CSV
    complaints.to_csv('data/complaints.csv', index=False)
    withdrawals.to_csv('data/withdrawals.csv', index=False)
    atms.to_csv('data/atm_locations.csv', index=False)
    
    # Save city information
    with open('data/cities.json', 'w') as f:
        json.dump(INDIAN_CITIES, f, indent=2)
    
    print(f"Generated {len(complaints)} complaints")
    print(f"Generated {len(withdrawals)} withdrawals")
    print(f"Generated {len(atms)} ATM locations")
    print("Data saved to data/ directory")
    
    return complaints, withdrawals, atms

if __name__ == "__main__":
    import os
    os.makedirs('data', exist_ok=True)
    save_data()