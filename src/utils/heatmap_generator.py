"""
Heatmap Generator for Risk Visualization
Creates interactive maps showing risk zones and predictions
"""

import folium
from folium.plugins import HeatMap, MarkerCluster
import pandas as pd
import json
import numpy as np

class HeatmapGenerator:
    def __init__(self):
        # Center map on India
        self.center_lat = 23.0
        self.center_lon = 78.0
        self.zoom_start = 5
        
    def create_risk_heatmap(self, hotspots, withdrawals_df=None):
        """Create heatmap showing risk zones"""
        # Create base map
        risk_map = folium.Map(
            location=[self.center_lat, self.center_lon],
            zoom_start=self.zoom_start,
            tiles='OpenStreetMap'
        )
        
        # Prepare heatmap data
        heat_data = []
        for hotspot in hotspots:
            # Weight by risk score
            weight = hotspot['risk_score'] / 100
            heat_data.append([hotspot['lat'], hotspot['lon'], weight])
        
        # Add heatmap layer
        if heat_data:
            HeatMap(
                heat_data,
                min_opacity=0.3,
                max_zoom=18,
                radius=25,
                blur=20,
                gradient={
                    0.4: 'blue',
                    0.6: 'yellow',
                    0.8: 'orange',
                    1.0: 'red'
                }
            ).add_to(risk_map)
        
        # Add hotspot markers
        for hotspot in hotspots[:10]:  # Top 10 hotspots
            color = self._get_marker_color(hotspot['risk_score'])
            folium.Marker(
                location=[hotspot['lat'], hotspot['lon']],
                popup=f"""
                <b>Risk Score:</b> {hotspot['risk_score']:.1f}<br>
                <b>Frequency:</b> {hotspot['frequency']}<br>
                <b>Total Amount:</b> ₹{hotspot['total_amount']:,.0f}
                """,
                icon=folium.Icon(color=color, icon='alert')
            ).add_to(risk_map)
        
        # Add city boundaries
        self._add_city_boundaries(risk_map)
        
        return risk_map
    
    def create_prediction_map(self, alerts, atm_locations=None):
        """Create map showing predicted withdrawal locations"""
        # Create base map
        prediction_map = folium.Map(
            location=[self.center_lat, self.center_lon],
            zoom_start=self.zoom_start,
            tiles='OpenStreetMap'
        )
        
        # Add prediction markers
        marker_cluster = MarkerCluster().add_to(prediction_map)
        
        for alert in alerts:
            # Add alert marker
            color = self._get_marker_color(alert['risk_score'])
            
            # Add predicted locations
            for loc in alert.get('predicted_locations', [])[:3]:
                folium.Marker(
                    location=[loc['lat'], loc['lon']],
                    popup=f"""
                    <b>Complaint ID:</b> {alert['complaint_id']}<br>
                    <b>Risk Score:</b> {loc['risk_score']:.1f}<br>
                    <b>Crime Type:</b> {alert['crime_type']}<br>
                    <b>Amount:</b> ₹{alert['amount']:,.0f}<br>
                    <b>Est. Time:</b> {loc['estimated_time']}
                    """,
                    icon=folium.Icon(color=color, icon='warning', prefix='fa')
                ).add_to(marker_cluster)
        
        # Add ATM locations if provided
        if atm_locations is not None:
            self._add_atm_markers(prediction_map, atm_locations)
        
        return prediction_map
    
    def create_combined_map(self, hotspots, alerts, atms_df):
        """Create comprehensive map with all elements"""
        # Create base map
        combined_map = folium.Map(
            location=[self.center_lat, self.center_lon],
            zoom_start=self.zoom_start,
            tiles='OpenStreetMap'
        )
        
        # Add heatmap layer
        heat_data = [[h['lat'], h['lon'], h['risk_score']/100] for h in hotspots]
        if heat_data:
            HeatMap(
                heat_data,
                min_opacity=0.2,
                max_zoom=18,
                radius=30,
                blur=25,
                gradient={
                    0.4: 'blue',
                    0.6: 'yellow',
                    0.8: 'orange',
                    1.0: 'red'
                }
            ).add_to(combined_map)
        
        # Add layers control
        hotspot_layer = folium.FeatureGroup(name='Hotspots', show=True)
        alert_layer = folium.FeatureGroup(name='Active Alerts', show=True)
        atm_layer = folium.FeatureGroup(name='ATM Locations', show=False)
        
        # Add hotspot markers
        for hotspot in hotspots[:10]:
            color = self._get_marker_color(hotspot['risk_score'])
            folium.CircleMarker(
                location=[hotspot['lat'], hotspot['lon']],
                radius=10,
                popup=f"Risk Score: {hotspot['risk_score']:.1f}",
                color=color,
                fill=True,
                fillOpacity=0.7
            ).add_to(hotspot_layer)
        
        # Add alert markers
        for alert in alerts[:20]:
            for loc in alert.get('predicted_locations', [])[:1]:
                folium.Marker(
                    location=[loc['lat'], loc['lon']],
                    popup=f"Alert: {alert['complaint_id']}<br>Risk: {alert['risk_level']}",
                    icon=folium.Icon(color='red', icon='exclamation-triangle', prefix='fa')
                ).add_to(alert_layer)
        
        # Add ATM markers
        for _, atm in atms_df.sample(min(100, len(atms_df))).iterrows():
            folium.CircleMarker(
                location=[atm['lat'], atm['lon']],
                radius=3,
                popup=f"ATM: {atm['atm_id']}<br>Bank: {atm['bank']}",
                color='green',
                fill=True,
                fillOpacity=0.5
            ).add_to(atm_layer)
        
        # Add layers to map
        hotspot_layer.add_to(combined_map)
        alert_layer.add_to(combined_map)
        atm_layer.add_to(combined_map)
        
        # Add layer control
        folium.LayerControl().add_to(combined_map)
        
        # Add legend
        self._add_legend(combined_map)
        
        return combined_map
    
    def _get_marker_color(self, risk_score):
        """Get marker color based on risk score"""
        if risk_score >= 75:
            return 'red'
        elif risk_score >= 50:
            return 'orange'
        elif risk_score >= 25:
            return 'yellow'
        else:
            return 'green'
    
    def _add_city_boundaries(self, map_obj):
        """Add city boundary circles"""
        with open('data/cities.json', 'r') as f:
            cities = json.load(f)
        
        for city_name, city_info in cities.items():
            folium.Circle(
                location=[city_info['lat'], city_info['lon']],
                radius=20000,  # 20km radius
                popup=city_name,
                color='blue',
                fill=False,
                weight=1,
                opacity=0.5
            ).add_to(map_obj)
    
    def _add_atm_markers(self, map_obj, atm_df):
        """Add ATM location markers"""
        # Sample ATMs to avoid overcrowding
        sample_atms = atm_df.sample(min(200, len(atm_df)))
        
        for _, atm in sample_atms.iterrows():
            folium.CircleMarker(
                location=[atm['lat'], atm['lon']],
                radius=2,
                popup=f"ATM: {atm['atm_id']}",
                color='green',
                fill=True,
                fillOpacity=0.3
            ).add_to(map_obj)
    
    def _add_legend(self, map_obj):
        """Add legend to map"""
        legend_html = '''
        <div style="position: fixed; 
                    bottom: 50px; right: 50px; width: 200px; height: 150px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:14px; padding: 10px">
        <p align="center"><b>Risk Level Legend</b></p>
        <p><span style="color:red;">●</span> Critical Risk (75-100)</p>
        <p><span style="color:orange;">●</span> High Risk (50-75)</p>
        <p><span style="color:yellow;">●</span> Medium Risk (25-50)</p>
        <p><span style="color:green;">●</span> Low Risk (0-25)</p>
        </div>
        '''
        map_obj.get_root().html.add_child(folium.Element(legend_html))
    
    def save_map(self, map_obj, filename):
        """Save map to HTML file"""
        map_obj.save(filename)
        print(f"Map saved to {filename}")

if __name__ == "__main__":
    # Test the heatmap generator
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    from models.prediction_engine import CybercrimePredictor
    
    # Load model and data
    predictor = CybercrimePredictor()
    predictor.load_data()
    
    # Train model if not already done
    print("Training model...")
    hotspots = predictor.identify_hotspots()
    predictor.train_risk_model()
    
    # Generate alerts
    alerts = predictor.generate_alerts(threshold=30)
    
    # Create heatmap
    generator = HeatmapGenerator()
    
    # Create different types of maps
    risk_map = generator.create_risk_heatmap(hotspots)
    generator.save_map(risk_map, 'static/risk_heatmap.html')
    
    prediction_map = generator.create_prediction_map(alerts, predictor.atms)
    generator.save_map(prediction_map, 'static/prediction_map.html')
    
    combined_map = generator.create_combined_map(hotspots, alerts, predictor.atms)
    generator.save_map(combined_map, 'static/combined_map.html')
    
    print("Heatmaps generated successfully!")