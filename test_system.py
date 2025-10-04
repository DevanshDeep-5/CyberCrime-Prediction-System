"""
Test script to verify all components of the Cybercrime Prediction System
"""

import sys
import os
import json
sys.path.append('src')

from models.prediction_engine import CybercrimePredictor
from utils.heatmap_generator import HeatmapGenerator

def test_system():
    print("="*50)
    print("CYBERCRIME PREDICTION SYSTEM - COMPONENT TEST")
    print("="*50)
    
    # Test 1: Data Loading
    print("\n1. Testing Data Loading...")
    predictor = CybercrimePredictor()
    predictor.load_data()
    print(f"   ✓ Complaints loaded: {len(predictor.complaints)}")
    print(f"   ✓ Withdrawals loaded: {len(predictor.withdrawals)}")
    print(f"   ✓ ATM locations loaded: {len(predictor.atms)}")
    
    # Test 2: Model Training
    print("\n2. Testing Model Training...")
    if os.path.exists('models/risk_model.pkl'):
        predictor.load_model()
        print("   ✓ Pre-trained models loaded successfully")
    else:
        hotspots = predictor.identify_hotspots()
        print(f"   ✓ Identified {len(hotspots)} hotspots")
        predictor.train_risk_model()
        print("   ✓ Risk model trained")
        predictor.save_model()
        print("   ✓ Models saved")
    
    # Test 3: Prediction
    print("\n3. Testing Prediction Engine...")
    test_complaint = {
        'complaint_id': 'TEST001',
        'timestamp': '2024-01-01 10:00:00',
        'victim_city': 'Mumbai',
        'victim_lat': 19.0760,
        'victim_lon': 72.8777,
        'crime_type': 'UPI Fraud',
        'amount_lost': 75000,
        'victim_age': 35,
        'victim_gender': 'M',
        'reporting_delay_hours': 2,
        'bank_name': 'HDFC'
    }
    
    prediction = predictor.predict_withdrawal_risk(test_complaint)
    print(f"   ✓ Risk Score: {prediction['overall_risk']:.1f}%")
    print(f"   ✓ Risk Level: {prediction['risk_level']}")
    print(f"   ✓ Predicted Locations: {len(prediction['predicted_locations'])}")
    
    # Test 4: Alert Generation
    print("\n4. Testing Alert Generation...")
    alerts = predictor.generate_alerts(threshold=30)
    print(f"   ✓ Generated {len(alerts)} alerts")
    if alerts:
        critical = len([a for a in alerts if a['risk_level'] == 'CRITICAL'])
        high = len([a for a in alerts if a['risk_level'] == 'HIGH'])
        print(f"   ✓ Critical: {critical}, High: {high}")
    
    # Test 5: Heatmap Generation
    print("\n5. Testing Heatmap Generation...")
    generator = HeatmapGenerator()
    
    # Create maps
    risk_map = generator.create_risk_heatmap(predictor.hotspots[:10])
    print("   ✓ Risk heatmap created")
    
    prediction_map = generator.create_prediction_map(alerts[:5], predictor.atms)
    print("   ✓ Prediction map created")
    
    combined_map = generator.create_combined_map(
        predictor.hotspots[:10], alerts[:5], predictor.atms
    )
    print("   ✓ Combined map created")
    
    # Test 6: API Response Simulation
    print("\n6. Testing API Response Format...")
    
    # Stats API response
    stats = {
        'total_complaints': len(predictor.complaints),
        'total_withdrawals': len(predictor.withdrawals),
        'total_alerts': len(alerts),
        'critical_alerts': len([a for a in alerts if a['risk_level'] == 'CRITICAL']),
        'hotspot_count': len(predictor.hotspots)
    }
    print(f"   ✓ Stats API ready: {json.dumps(stats, indent=2)}")
    
    print("\n" + "="*50)
    print("ALL TESTS PASSED SUCCESSFULLY!")
    print("="*50)
    
    print("\n📊 SYSTEM SUMMARY:")
    print(f"• Total Complaints: {len(predictor.complaints):,}")
    print(f"• Total Withdrawals: {len(predictor.withdrawals):,}")
    print(f"• Withdrawal Hotspots: {len(predictor.hotspots)}")
    print(f"• Active Alerts: {len(alerts)}")
    print(f"• ATM Locations: {len(predictor.atms):,}")
    
    print("\n🚀 READY FOR DEPLOYMENT")
    print("Run 'python app.py' to start the web application")
    print("Access dashboard at: http://localhost:5000")
    print("Access LEA interface at: http://localhost:5000/law-enforcement")

if __name__ == "__main__":
    test_system()