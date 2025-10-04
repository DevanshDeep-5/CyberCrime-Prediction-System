# Cybercrime Prediction MVP - I4C

## Predictive Analytics Framework for Cybercrime Complaints

A comprehensive system that predicts likely cash withdrawal locations from cybercrime complaints, enabling proactive law enforcement intervention.

## 🎯 Key Features

### 1. **Predictive Analytics Engine**
- Machine Learning models to predict withdrawal risk
- DBSCAN clustering for hotspot identification
- Random Forest classifier for risk assessment
- Real-time risk scoring (0-100%)

### 2. **Risk Heatmap Dashboard**
- Interactive geospatial visualization
- Multiple map layers (Risk, Predictions, Combined)
- Real-time alert tracking
- ATM location mapping

### 3. **Law Enforcement Interface**
- Priority alert management
- Actionable intelligence generation
- Resource deployment recommendations
- One-click team deployment and bank alerts

### 4. **Alert & Notification System**
- Configurable risk thresholds
- Real-time alert generation
- Risk level categorization (Critical/High/Medium/Low)
- Predictive location identification

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager

### Installation

1. Clone the repository:
```bash
cd ~/cybercrime-prediction-mvp
```

2. Activate virtual environment:
```bash
source venv/bin/activate
```

3. Install dependencies (if not already installed):
```bash
pip install -r requirements.txt
```

### Running the Application

1. Start the Flask server:
```bash
python app.py
```

2. Open your browser and navigate to:
- Main Dashboard: `http://localhost:5000`
- Law Enforcement Interface: `http://localhost:5000/law-enforcement`

## 📊 System Architecture

```
cybercrime-prediction-mvp/
├── app.py                  # Main Flask application
├── src/
│   ├── models/
│   │   └── prediction_engine.py  # ML models and prediction logic
│   ├── data/
│   │   └── generate_data.py      # Synthetic data generator
│   └── utils/
│       └── heatmap_generator.py  # Map visualization utilities
├── templates/
│   ├── dashboard.html          # Main dashboard interface
│   └── law_enforcement.html   # LEA interface
├── data/                       # Generated datasets
│   ├── complaints.csv
│   ├── withdrawals.csv
│   ├── atm_locations.csv
│   └── cities.json
└── models/                     # Saved ML models
    ├── risk_model.pkl
    ├── scaler.pkl
    └── hotspots.json
```

## 🔍 How It Works

### Data Flow
1. **Complaint Registration**: New cybercrime complaints are registered with details
2. **Feature Extraction**: System extracts relevant features (location, amount, crime type, etc.)
3. **Risk Prediction**: ML model predicts withdrawal risk probability
4. **Location Prediction**: Identifies likely ATM/withdrawal locations
5. **Alert Generation**: Creates alerts for high-risk cases
6. **Actionable Intelligence**: Provides specific recommendations for law enforcement

### Machine Learning Pipeline
- **Training Data**: 2000+ synthetic complaints with withdrawal patterns
- **Features**: Time-based, location, amount, crime type, victim demographics
- **Models**: 
  - DBSCAN for spatial clustering
  - Random Forest for risk classification
  - StandardScaler for feature normalization

## 📈 API Endpoints

### Core APIs
- `GET /api/stats` - System statistics
- `GET /api/alerts` - Current alerts list
- `GET /api/hotspots` - Withdrawal hotspots
- `POST /api/predict` - Predict risk for new complaint
- `GET /api/map/<type>` - Generate maps (risk/prediction/combined)
- `GET /api/report/<id>` - Detailed complaint report

### Configuration APIs
- `POST /api/refresh-alerts` - Refresh alerts with new threshold
- `GET /api/cities` - Available cities
- `GET /api/crime-types` - Crime type categories

## 🎨 User Interfaces

### Main Dashboard
- Real-time statistics display
- Interactive risk heatmap
- Recent alerts panel
- New complaint risk assessment form

### Law Enforcement Interface
- Priority alerts for immediate action
- Active hotspot monitoring
- Actionable intelligence recommendations
- Resource deployment tracking
- Quick action buttons (Deploy Team, Alert Banks)

## 🔐 Security Considerations

**Note**: This is an MVP implementation. For production deployment:
- Add authentication and authorization
- Implement secure API endpoints
- Use HTTPS for all communications
- Add data encryption for sensitive information
- Implement audit logging
- Add rate limiting and DDoS protection

## 📊 Performance Metrics

The system achieves:
- Risk prediction accuracy: ~75-80% (on synthetic data)
- Alert generation time: <1 second
- Map rendering: <2 seconds
- Dashboard refresh: Real-time (30-second intervals)

## 🚦 Risk Levels

- **CRITICAL** (75-100%): Immediate action required
- **HIGH** (50-75%): Urgent attention needed
- **MEDIUM** (25-50%): Monitor closely
- **LOW** (0-25%): Standard monitoring

## 🛠️ Future Enhancements

1. **Advanced Analytics**
   - Deep learning models for pattern recognition
   - Time-series forecasting
   - Network analysis for fraud rings

2. **Integration Capabilities**
   - Bank API integration for real-time transaction monitoring
   - SMS/Email alert system
   - Mobile application for field officers

3. **Enhanced Features**
   - Multi-language support
   - Voice-based complaint registration
   - Blockchain for evidence management
   - AI chatbot for victim assistance

## 📝 Testing

To test the system:

1. Access the main dashboard
2. View the risk heatmap and current alerts
3. Submit a new complaint prediction with high-risk parameters:
   - Crime Type: UPI Fraud
   - Amount: ₹100,000+
   - City: Mumbai/Delhi
4. Check the law enforcement interface for generated alerts
5. Test action buttons (Deploy Team, Alert Banks)

## 🤝 Contributing

This is an MVP demonstration. For production implementation:
- Follow security best practices
- Add comprehensive error handling
- Implement proper logging
- Add unit and integration tests
- Document all APIs thoroughly

## 📞 Support

For questions about this MVP:
- Review the code documentation
- Check the API endpoints
- Test with different parameters

## ⚖️ Disclaimer

This is a demonstration MVP using synthetic data. Real deployment would require:
- Actual crime data from official sources
- Compliance with data protection regulations
- Security clearance and authorization
- Integration with official law enforcement systems
- Rigorous testing and validation

---

**Built for**: Ministry of Home Affairs (MHA) - Cyber & Information Security Division (I4C)  
**Purpose**: Smart India Hackathon 2024 - Problem Statement #25257  
**Status**: MVP/Demonstration