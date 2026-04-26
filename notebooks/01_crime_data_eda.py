"""
SafeWalk AI - Crime Data EDA Notebook
Exploratory Data Analysis of crime statistics for location-based risk scoring
"""

# %%
# Import libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta

# %%
# Load crime dataset
# In production: Load from Azure SQL or Cosmos DB
crime_data = pd.DataFrame({
    'location_id': range(1, 101),
    'latitude': np.random.uniform(-33.87, -33.86, 100),
    'longitude': np.random.uniform(151.20, 151.21, 100),
    'crime_count': np.random.poisson(5, 100),
    'time_of_day': np.random.choice(['morning', 'afternoon', 'evening', 'night'], 100),
    'crime_type': np.random.choice(['theft', 'assault', 'harassment', 'robbery'], 100),
})

print("Crime Dataset Shape:", crime_data.shape)
print("\nFirst few records:")
print(crime_data.head())

# %%
# Crime by time of day
crime_by_time = crime_data.groupby('time_of_day')['crime_count'].sum().sort_values(ascending=False)
print("\nCrime Count by Time of Day:")
print(crime_by_time)

# Visualize
plt.figure(figsize=(10, 6))
crime_by_time.plot(kind='bar', color='steelblue')
plt.title('Crime Incidents by Time of Day')
plt.xlabel('Time of Day')
plt.ylabel('Crime Count')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# %%
# Crime by type
crime_by_type = crime_data['crime_type'].value_counts()
print("\nCrime by Type:")
print(crime_by_type)

# Pie chart
plt.figure(figsize=(10, 6))
crime_by_type.plot(kind='pie', autopct='%1.1f%%', colors=['#ff9999', '#66b3ff', '#99ff99', '#ffcc99'])
plt.title('Distribution of Crime Types')
plt.ylabel('')
plt.tight_layout()
plt.show()

# %%
# Geographic risk analysis
# Create risk score based on crime density
crime_data['risk_score'] = (crime_data['crime_count'] - crime_data['crime_count'].min()) / \
                           (crime_data['crime_count'].max() - crime_data['crime_count'].min())

print("\nRisk Score Statistics:")
print(crime_data['risk_score'].describe())

# %%
# High-risk areas (top 20%)
threshold = crime_data['risk_score'].quantile(0.8)
high_risk = crime_data[crime_data['risk_score'] >= threshold]

print(f"\nHigh-Risk Areas (top 20%, threshold: {threshold:.2f}):")
print(f"Count: {len(high_risk)}")
print(f"Average risk score: {high_risk['risk_score'].mean():.3f}")

# %%
# Visualization: Geographic heatmap
plt.figure(figsize=(12, 8))
scatter = plt.scatter(crime_data['longitude'], crime_data['latitude'], 
                     c=crime_data['risk_score'], cmap='RdYlGn_r', 
                     s=100, alpha=0.6, edgecolors='black', linewidth=0.5)
plt.colorbar(scatter, label='Risk Score')
plt.title('Geographic Distribution of Crime Risk')
plt.xlabel('Longitude')
plt.ylabel('Latitude')
plt.tight_layout()
plt.show()

# %%
# Time-based risk analysis
time_risk = crime_data.groupby('time_of_day')['risk_score'].mean().sort_values(ascending=False)
print("\nAverage Risk Score by Time of Day:")
print(time_risk)

# %%
# Summary statistics
print("\n" + "="*50)
print("CRIME DATA ANALYSIS SUMMARY")
print("="*50)
print(f"Total locations analyzed: {len(crime_data)}")
print(f"Total crime incidents: {crime_data['crime_count'].sum()}")
print(f"Average incidents per location: {crime_data['crime_count'].mean():.2f}")
print(f"Most dangerous time: {crime_by_time.idxmax()}")
print(f"Most common crime type: {crime_by_type.idxmax()}")
print(f"High-risk areas: {len(high_risk)} ({100*len(high_risk)/len(crime_data):.1f}%)")
