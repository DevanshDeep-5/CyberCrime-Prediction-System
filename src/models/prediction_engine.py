"""
Predictive Analytics Engine for Cybercrime Withdrawal Prediction
Uses ML models to predict likely cash withdrawal locations
"""

import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from datetime import datetime, timedelta
import pickle
import os
import json

class CybercrimePredictor:
    def __init__(self):
        self.scaler = StandardScaler()
        self.clustering_model = DBSCAN(eps=0.3, min_samples=5)
        self.risk_model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.hotspots = []
        
    def load_data(self):
        """Load the datasets"""
        self.complaints = pd.read_csv('data/complaints.csv')
        self.withdrawals = pd.read_csv('data/withdrawals.csv')
        self.atms = pd.read_csv('data/atm_locations.csv')
        
        # Convert timestamp strings to datetime
        self.complaints['timestamp'] = pd.to_datetime(self.complaints['timestamp'])
        self.withdrawals['withdrawal_timestamp'] = pd.to_datetime(self.withdrawals['withdrawal_timestamp'])
        
        with open('data/cities.json', 'r') as f:
            self.cities = json.load(f)
        
        return self
    
    def extract_features(self, complaint_data=None):
        """Extract features from complaint data"""
        if complaint_data is None:
            complaint_data = self.complaints
        
        features = pd.DataFrame()
        
        # Time-based features
        features['hour'] = pd.to_datetime(complaint_data['timestamp']).dt.hour
        features['day_of_week'] = pd.to_datetime(complaint_data['timestamp']).dt.dayofweek
        features['month'] = pd.to_datetime(complaint_data['timestamp']).dt.month
        
        # Amount features
        features['amount_log'] = np.log1p(complaint_data['amount_lost'])
        features['amount_category'] = pd.cut(complaint_data['amount_lost'], 
                                            bins=[0, 10000, 50000, 100000, float('inf')],
                                            labels=[1, 2, 3, 4]).astype('float')
        
        # Crime type encoding
        crime_type_map = {ct: i for i, ct in enumerate(self.complaints['crime_type'].unique())}
        features['crime_type_encoded'] = complaint_data['crime_type'].map(crime_type_map).fillna(0)
        
        # Victim features
        features['victim_age_group'] = pd.cut(complaint_data['victim_age'],
                                             bins=[0, 25, 40, 60, 100],
                                             labels=[1, 2, 3, 4]).astype('float')
        
        # Location features
        features['victim_lat'] = complaint_data['victim_lat']
        features['victim_lon'] = complaint_data['victim_lon']
        
        # Reporting delay
        features['reporting_delay'] = complaint_data['reporting_delay_hours']
        
        return features
    
    def identify_hotspots(self):
        """Identify withdrawal hotspots using clustering"""
        # Get withdrawal locations
        withdrawal_coords = self.withdrawals[['withdrawal_lat', 'withdrawal_lon']].values
        
        # Fit DBSCAN clustering
        clusters = self.clustering_model.fit_predict(withdrawal_coords)
        
        # Identify hotspots (clusters with significant withdrawals)
        hotspots = []
        for cluster_id in set(clusters):
            if cluster_id == -1:  # Noise points
                continue
            
            cluster_points = withdrawal_coords[clusters == cluster_id]
            center_lat = cluster_points[:, 0].mean()
            center_lon = cluster_points[:, 1].mean()
            
            # Calculate risk score based on frequency and recency
            cluster_withdrawals = self.withdrawals[clusters == cluster_id]
            total_amount = cluster_withdrawals['amount'].sum()
            frequency = len(cluster_withdrawals)
            
            # Recency score (more recent = higher score)
            latest_withdrawal = pd.to_datetime(cluster_withdrawals['withdrawal_timestamp']).max()
            days_since = (datetime.now() - latest_withdrawal).days
            recency_score = max(0, 100 - days_since)
            
            risk_score = (frequency * 10 + total_amount / 10000 + recency_score) / 3
            
            hotspots.append({
                'lat': center_lat,
                'lon': center_lon,
                'risk_score': min(100, risk_score),
                'frequency': frequency,
                'total_amount': total_amount,
                'cluster_size': len(cluster_points)
            })
        
        self.hotspots = sorted(hotspots, key=lambda x: x['risk_score'], reverse=True)
        return self.hotspots
    
    def train_risk_model(self):
        """Train a model to predict withdrawal risk"""
        # Prepare training data
        features = self.extract_features()
        
        # Create labels (1 if complaint led to withdrawal, 0 otherwise)
        withdrawal_complaint_ids = set(self.withdrawals['complaint_id'].unique())
        labels = self.complaints['complaint_id'].isin(withdrawal_complaint_ids).astype(int)
        
        # Handle missing values
        features = features.fillna(0)
        
        # Scale features
        features_scaled = self.scaler.fit_transform(features)
        
        # Train model
        self.risk_model.fit(features_scaled, labels)
        
        # Calculate feature importance
        feature_importance = pd.DataFrame({
            'feature': features.columns,
            'importance': self.risk_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return feature_importance
    
    def predict_withdrawal_risk(self, new_complaint):
        """Predict withdrawal risk for new complaint"""
        # Extract features for the new complaint
        features = self.extract_features(pd.DataFrame([new_complaint]))
        features_scaled = self.scaler.transform(features.fillna(0))
        
        # Predict probability
        risk_probability = self.risk_model.predict_proba(features_scaled)[0][1]
        
        # Get predicted locations based on hotspots
        predicted_locations = []
        for hotspot in self.hotspots[:5]:  # Top 5 hotspots
            location_risk = risk_probability * (hotspot['risk_score'] / 100)
            predicted_locations.append({
                'lat': hotspot['lat'],
                'lon': hotspot['lon'],
                'risk_score': location_risk * 100,
                'estimated_time': '2-48 hours',
                'nearby_atms': self.get_nearby_atms(hotspot['lat'], hotspot['lon'])
            })
        
        return {
            'overall_risk': risk_probability * 100,
            'risk_level': self.get_risk_level(risk_probability * 100),
            'predicted_locations': predicted_locations
        }
    
    def get_nearby_atms(self, lat, lon, radius=0.05):
        """Get ATMs near a location"""
        nearby = self.atms[
            (abs(self.atms['lat'] - lat) < radius) & 
            (abs(self.atms['lon'] - lon) < radius)
        ]
        return nearby[['atm_id', 'bank', 'type']].to_dict('records')[:5]
    
    def get_risk_level(self, risk_score):
        """Categorize risk level"""
        if risk_score >= 75:
            return 'CRITICAL'
        elif risk_score >= 50:
            return 'HIGH'
        elif risk_score >= 25:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def generate_alerts(self, threshold=50):
        """Generate alerts for high-risk predictions"""
        recent_complaints = self.complaints[
            pd.to_datetime(self.complaints['timestamp']) > datetime.now() - timedelta(days=1)
        ]
        
        alerts = []
        for _, complaint in recent_complaints.iterrows():
            prediction = self.predict_withdrawal_risk(complaint.to_dict())
            
            if prediction['overall_risk'] >= threshold:
                alert = {
                    'complaint_id': complaint['complaint_id'],
                    'timestamp': datetime.now().isoformat(),
                    'risk_score': prediction['overall_risk'],
                    'risk_level': prediction['risk_level'],
                    'victim_city': complaint['victim_city'],
                    'amount': complaint['amount_lost'],
                    'crime_type': complaint['crime_type'],
                    'predicted_locations': prediction['predicted_locations'][:3]
                }
                alerts.append(alert)
        
        return sorted(alerts, key=lambda x: x['risk_score'], reverse=True)
    
    def save_model(self, filepath='models/'):
        """Save trained models"""
        os.makedirs(filepath, exist_ok=True)
        
        with open(f'{filepath}risk_model.pkl', 'wb') as f:
            pickle.dump(self.risk_model, f)
        
        with open(f'{filepath}scaler.pkl', 'wb') as f:
            pickle.dump(self.scaler, f)
        
        with open(f'{filepath}hotspots.json', 'w') as f:
            json.dump(self.hotspots, f)
        
        print(f"Models saved to {filepath}")
    
    def load_model(self, filepath='models/'):
        """Load saved models"""
        with open(f'{filepath}risk_model.pkl', 'rb') as f:
            self.risk_model = pickle.load(f)
        
        with open(f'{filepath}scaler.pkl', 'rb') as f:
            self.scaler = pickle.load(f)
        
        with open(f'{filepath}hotspots.json', 'r') as f:
            self.hotspots = json.load(f)
        
        print(f"Models loaded from {filepath}")
        return self

if __name__ == "__main__":
    # Initialize and train the predictor
    predictor = CybercrimePredictor()
    predictor.load_data()
    
    print("Identifying hotspots...")
    hotspots = predictor.identify_hotspots()
    print(f"Found {len(hotspots)} withdrawal hotspots")
    
    print("\nTraining risk model...")
    feature_importance = predictor.train_risk_model()
    print("\nTop 5 important features:")
    print(feature_importance.head())
    
    print("\nGenerating alerts...")
    alerts = predictor.generate_alerts(threshold=30)
    print(f"Generated {len(alerts)} alerts")
    
    # Save the model
    predictor.save_model()
    print("\nModel training complete!")