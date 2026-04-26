"""
SafeWalk AI - Risk Scoring Prototype Notebook
Development and testing of the risk scoring algorithm
"""

# %%
# Import libraries
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from enum import Enum

# %%
# Define Risk Levels
class RiskLevel(Enum):
    SAFE = "safe"
    CAUTION = "caution"
    WARNING = "warning"
    DANGER = "danger"

# %%
# Generate sample data for testing
np.random.seed(42)
n_samples = 1000

# Create synthetic sensor data
test_data = pd.DataFrame({
    'audio_score': np.random.uniform(0, 1, n_samples),
    'visual_score': np.random.uniform(0, 1, n_samples),
    'context_score': np.random.uniform(0, 1, n_samples),
    'location_score': np.random.uniform(0, 1, n_samples),
})

print(f"Generated {n_samples} test samples")
print("\nData sample:")
print(test_data.head())

# %%
# Risk Scoring Engine - Weighted Combination
WEIGHTS = {
    'audio': 0.35,
    'visual': 0.25,
    'context': 0.20,
    'location': 0.20,
}

DANGER_THRESHOLD = 0.72
WARNING_THRESHOLD = 0.50
CAUTION_THRESHOLD = 0.30

def calculate_risk_score(row):
    """Calculate final risk score using weighted combination"""
    score = (
        row['audio_score'] * WEIGHTS['audio'] +
        row['visual_score'] * WEIGHTS['visual'] +
        row['context_score'] * WEIGHTS['context'] +
        row['location_score'] * WEIGHTS['location']
    )
    return np.clip(score, 0.0, 1.0)

def classify_risk(score):
    """Classify risk level based on score"""
    if score >= DANGER_THRESHOLD:
        return RiskLevel.DANGER
    elif score >= WARNING_THRESHOLD:
        return RiskLevel.WARNING
    elif score >= CAUTION_THRESHOLD:
        return RiskLevel.CAUTION
    else:
        return RiskLevel.SAFE

# %%
# Apply risk calculation
test_data['risk_score'] = test_data.apply(calculate_risk_score, axis=1)
test_data['risk_level'] = test_data['risk_score'].apply(classify_risk)

print("\nRisk Score Statistics:")
print(test_data['risk_score'].describe())

print("\nRisk Level Distribution:")
print(test_data['risk_level'].value_counts())

# %%
# Verify weights
print("\nWeight verification:")
print(f"Audio weight: {WEIGHTS['audio']}")
print(f"Visual weight: {WEIGHTS['visual']}")
print(f"Context weight: {WEIGHTS['context']}")
print(f"Location weight: {WEIGHTS['location']}")
print(f"Total: {sum(WEIGHTS.values())}")

# %%
# Test case: High audio score should increase risk
test_high_audio = test_data[test_data['audio_score'] > 0.8]
test_low_audio = test_data[test_data['audio_score'] < 0.2]

print(f"\nHigh audio score (>0.8) - avg risk: {test_high_audio['risk_score'].mean():.3f}")
print(f"Low audio score (<0.2) - avg risk: {test_low_audio['risk_score'].mean():.3f}")

# %%
# Visualization: Risk score distribution
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Risk score histogram
axes[0, 0].hist(test_data['risk_score'], bins=30, color='steelblue', edgecolor='black')
axes[0, 0].axvline(DANGER_THRESHOLD, color='red', linestyle='--', label=f'Danger: {DANGER_THRESHOLD}')
axes[0, 0].axvline(WARNING_THRESHOLD, color='orange', linestyle='--', label=f'Warning: {WARNING_THRESHOLD}')
axes[0, 0].set_title('Distribution of Risk Scores')
axes[0, 0].set_xlabel('Risk Score')
axes[0, 0].set_ylabel('Frequency')
axes[0, 0].legend()
axes[0, 0].grid(True, alpha=0.3)

# Risk level distribution
risk_counts = test_data['risk_level'].value_counts()
colors_map = {
    RiskLevel.SAFE: 'green',
    RiskLevel.CAUTION: 'yellow',
    RiskLevel.WARNING: 'orange',
    RiskLevel.DANGER: 'red',
}
colors = [colors_map.get(level, 'gray') for level in risk_counts.index]
axes[0, 1].bar(range(len(risk_counts)), risk_counts.values, color=colors, edgecolor='black')
axes[0, 1].set_xticks(range(len(risk_counts)))
axes[0, 1].set_xticklabels([level.value for level in risk_counts.index])
axes[0, 1].set_title('Risk Level Distribution')
axes[0, 1].set_ylabel('Count')
axes[0, 1].grid(True, alpha=0.3, axis='y')

# Component contributions
avg_components = {
    'Audio': test_data['audio_score'].mean() * WEIGHTS['audio'],
    'Visual': test_data['visual_score'].mean() * WEIGHTS['visual'],
    'Context': test_data['context_score'].mean() * WEIGHTS['context'],
    'Location': test_data['location_score'].mean() * WEIGHTS['location'],
}
axes[1, 0].bar(avg_components.keys(), avg_components.values(), color=['skyblue', 'lightcoral', 'lightgreen', 'lightyellow'], edgecolor='black')
axes[1, 0].set_title('Average Component Contribution to Risk Score')
axes[1, 0].set_ylabel('Contribution')
axes[1, 0].grid(True, alpha=0.3, axis='y')

# Scatter: Audio vs Location score
scatter = axes[1, 1].scatter(
    test_data['audio_score'], 
    test_data['location_score'],
    c=test_data['risk_score'],
    cmap='RdYlGn_r',
    s=50,
    alpha=0.6,
    edgecolors='black',
    linewidth=0.5
)
axes[1, 1].set_xlabel('Audio Score')
axes[1, 1].set_ylabel('Location Score')
axes[1, 1].set_title('Risk Score vs Audio & Location')
cbar = plt.colorbar(scatter, ax=axes[1, 1])
cbar.set_label('Risk Score')
axes[1, 1].grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

# %%
# Emergency threshold test
emergency_threshold = DANGER_THRESHOLD
emergency_cases = test_data[test_data['risk_score'] >= emergency_threshold]

print(f"\nEmergency Trigger Analysis:")
print(f"Threshold: {emergency_threshold}")
print(f"Cases triggered: {len(emergency_cases)} ({100*len(emergency_cases)/len(test_data):.1f}%)")

if len(emergency_cases) > 0:
    print(f"\nEmergency case characteristics:")
    print(emergency_cases[['audio_score', 'visual_score', 'context_score', 'location_score', 'risk_score']].describe())

# %%
# Test extreme cases
print("\n" + "="*50)
print("EXTREME CASE TESTING")
print("="*50)

# All high scores
case_all_high = pd.DataFrame({
    'audio_score': [0.9],
    'visual_score': [0.9],
    'context_score': [0.9],
    'location_score': [0.9],
})
case_all_high['risk_score'] = case_all_high.apply(calculate_risk_score, axis=1)
case_all_high['risk_level'] = case_all_high['risk_score'].apply(classify_risk)
print(f"\nAll components high (0.9): Risk = {case_all_high['risk_score'].values[0]:.3f} [{case_all_high['risk_level'].values[0].value}]")

# All low scores
case_all_low = pd.DataFrame({
    'audio_score': [0.1],
    'visual_score': [0.1],
    'context_score': [0.1],
    'location_score': [0.1],
})
case_all_low['risk_score'] = case_all_low.apply(calculate_risk_score, axis=1)
case_all_low['risk_level'] = case_all_low['risk_score'].apply(classify_risk)
print(f"All components low (0.1): Risk = {case_all_low['risk_score'].values[0]:.3f} [{case_all_low['risk_level'].values[0].value}]")

# Only audio high
case_audio_only = pd.DataFrame({
    'audio_score': [0.95],
    'visual_score': [0.1],
    'context_score': [0.1],
    'location_score': [0.1],
})
case_audio_only['risk_score'] = case_audio_only.apply(calculate_risk_score, axis=1)
case_audio_only['risk_level'] = case_audio_only['risk_score'].apply(classify_risk)
print(f"Only audio high (0.95): Risk = {case_audio_only['risk_score'].values[0]:.3f} [{case_audio_only['risk_level'].values[0].value}]")

# %%
print("\n" + "="*50)
print("RISK SCORING PROTOTYPE SUMMARY")
print("="*50)
print(f"Samples analyzed: {len(test_data)}")
print(f"Average risk score: {test_data['risk_score'].mean():.3f}")
print(f"Danger cases: {len(emergency_cases)}")
print(f"Weight structure: Audio={WEIGHTS['audio']}, Visual={WEIGHTS['visual']}, Context={WEIGHTS['context']}, Location={WEIGHTS['location']}")
