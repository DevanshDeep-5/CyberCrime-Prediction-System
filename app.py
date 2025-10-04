"""
Cybercrime Prediction MVP - Main Flask Application
Web interface for predictive analytics dashboard
"""

from flask import Flask, render_template, jsonify, request, send_file
from flask_cors import CORS
import json
import pandas as pd
from datetime import datetime, timedelta
import os
import sys

# Add src to path
sys.path.append('src')

from models.prediction_engine import CybercrimePredictor
from utils.heatmap_generator import HeatmapGenerator

app = Flask(__name__)
CORS(app)

# Initialize global predictor
predictor = None
heatmap_generator = None
alerts_cache = []

def initialize_app():
    """Initialize the application with trained models"""
    global predictor, heatmap_generator, alerts_cache
    
    print("Initializing application...")
    predictor = CybercrimePredictor()
    predictor.load_data()
    
    # Check if model exists, otherwise train
    if os.path.exists('models/risk_model.pkl'):
        predictor.load_model()
    else:
        print("Training models...")
        predictor.identify_hotspots()
        predictor.train_risk_model()
        predictor.save_model()
    
    heatmap_generator = HeatmapGenerator()
    
    # Generate initial alerts
    alerts_cache = predictor.generate_alerts(threshold=30)
    print(f"Application initialized with {len(alerts_cache)} alerts")

@app.route('/')
def index():
    """Main dashboard"""
    return render_template('dashboard.html')

@app.route('/api/stats')
def get_stats():
    """Get overall statistics"""
    stats = {
        'total_complaints': len(predictor.complaints),
        'total_withdrawals': len(predictor.withdrawals),
        'total_alerts': len(alerts_cache),
        'critical_alerts': len([a for a in alerts_cache if a['risk_level'] == 'CRITICAL']),
        'high_alerts': len([a for a in alerts_cache if a['risk_level'] == 'HIGH']),
        'hotspot_count': len(predictor.hotspots),
        'last_update': datetime.now().isoformat()
    }
    return jsonify(stats)

@app.route('/api/alerts')
def get_alerts():
    """Get current alerts"""
    # Get query parameters
    limit = request.args.get('limit', 20, type=int)
    risk_level = request.args.get('risk_level', None)
    
    filtered_alerts = alerts_cache
    
    # Filter by risk level if specified
    if risk_level:
        filtered_alerts = [a for a in alerts_cache if a['risk_level'] == risk_level]
    
    return jsonify(filtered_alerts[:limit])

@app.route('/api/hotspots')
def get_hotspots():
    """Get withdrawal hotspots"""
    return jsonify(predictor.hotspots[:20])

@app.route('/api/predict', methods=['POST'])
def predict():
    """Predict risk for new complaint"""
    data = request.json
    
    # Create complaint record
    new_complaint = {
        'complaint_id': data.get('complaint_id', f'CC{datetime.now().timestamp()}'),
        'timestamp': datetime.now().isoformat(),
        'victim_city': data.get('victim_city', 'Mumbai'),
        'victim_lat': data.get('victim_lat', 19.0760),
        'victim_lon': data.get('victim_lon', 72.8777),
        'crime_type': data.get('crime_type', 'UPI Fraud'),
        'amount_lost': data.get('amount_lost', 50000),
        'victim_age': data.get('victim_age', 35),
        'victim_gender': data.get('victim_gender', 'M'),
        'reporting_delay_hours': data.get('reporting_delay_hours', 2),
        'bank_name': data.get('bank_name', 'HDFC')
    }
    
    # Get prediction
    prediction = predictor.predict_withdrawal_risk(new_complaint)
    
    # Add to alerts if high risk
    if prediction['overall_risk'] >= 50:
        alert = {
            'complaint_id': new_complaint['complaint_id'],
            'timestamp': new_complaint['timestamp'],
            'risk_score': prediction['overall_risk'],
            'risk_level': prediction['risk_level'],
            'victim_city': new_complaint['victim_city'],
            'amount': new_complaint['amount_lost'],
            'crime_type': new_complaint['crime_type'],
            'predicted_locations': prediction['predicted_locations'][:3]
        }
        alerts_cache.insert(0, alert)
    
    return jsonify(prediction)

@app.route('/api/map/<map_type>')
def get_map(map_type):
    """Generate and return map"""
    if map_type == 'risk':
        map_obj = heatmap_generator.create_risk_heatmap(predictor.hotspots)
    elif map_type == 'prediction':
        map_obj = heatmap_generator.create_prediction_map(alerts_cache[:20], predictor.atms)
    elif map_type == 'combined':
        map_obj = heatmap_generator.create_combined_map(
            predictor.hotspots, alerts_cache[:20], predictor.atms
        )
    else:
        return jsonify({'error': 'Invalid map type'}), 400
    
    # Save and return map
    filename = f'static/{map_type}_map_{datetime.now().timestamp()}.html'
    map_obj.save(filename)
    
    return send_file(filename)

@app.route('/api/cities')
def get_cities():
    """Get list of cities"""
    with open('data/cities.json', 'r') as f:
        cities = json.load(f)
    return jsonify(cities)

@app.route('/api/crime-types')
def get_crime_types():
    """Get list of crime types"""
    crime_types = predictor.complaints['crime_type'].unique().tolist()
    return jsonify(crime_types)

@app.route('/api/refresh-alerts', methods=['POST'])
def refresh_alerts():
    """Refresh alerts with new threshold"""
    threshold = request.json.get('threshold', 30)
    global alerts_cache
    alerts_cache = predictor.generate_alerts(threshold=threshold)
    
    return jsonify({
        'status': 'success',
        'alert_count': len(alerts_cache),
        'threshold': threshold
    })

@app.route('/law-enforcement')
def law_enforcement():
    """Law enforcement interface"""
    return render_template('law_enforcement.html')

@app.route('/api/report/<complaint_id>')
def get_report(complaint_id):
    """Get detailed report for a complaint"""
    # Find complaint
    complaint = predictor.complaints[predictor.complaints['complaint_id'] == complaint_id]
    
    if complaint.empty:
        return jsonify({'error': 'Complaint not found'}), 404
    
    complaint_dict = complaint.iloc[0].to_dict()
    
    # Get prediction
    prediction = predictor.predict_withdrawal_risk(complaint_dict)
    
    # Get withdrawal history if exists
    withdrawals = predictor.withdrawals[predictor.withdrawals['complaint_id'] == complaint_id]
    
    report = {
        'complaint': complaint_dict,
        'prediction': prediction,
        'withdrawals': withdrawals.to_dict('records') if not withdrawals.empty else [],
        'generated_at': datetime.now().isoformat()
    }
    
    return jsonify(report)

if __name__ == '__main__':
    initialize_app()
    app.run(debug=True, port=5000)