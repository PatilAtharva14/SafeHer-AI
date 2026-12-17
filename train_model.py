import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib

# Load dataset
df = pd.read_csv(r"C:\Users\Saee\Desktop\women\data\crime_data.csv")

print("Columns found in dataset:", df.columns.tolist())

# Create target column with median-based threshold
threshold = df['crime_count'].median()
df['is_safe'] = df['crime_count'].apply(lambda x: 1 if x < threshold else 0)

print("Class distribution:\n", df['is_safe'].value_counts())

# Select features
X = df[['latitude', 'longitude', 'hour', 'crime_count']]
y = df['is_safe']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train Random Forest with class balancing
model = RandomForestClassifier(n_estimators=200, random_state=42, class_weight='balanced')
model.fit(X_train, y_train)

# Evaluate accuracy
y_pred = model.predict(X_test)
print("✅ Model trained successfully!")
print("🔹 Accuracy:", accuracy_score(y_test, y_pred))

# Save model
joblib.dump(model, r"C:\Users\Saee\Desktop\women\safety_model.pkl")
print("💾 Model saved as safety_model.pkl")
