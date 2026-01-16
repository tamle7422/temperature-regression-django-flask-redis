import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
import pickle
import pandas as pd

def train_temperature_model():
    # Load training data
    data = pd.read_csv('train_data.csv')
    X = data['day'].values.reshape(-1, 1)
    y = data['temperature'].values
    
    # Create polynomial features for better fit
    poly = PolynomialFeatures(degree=3)
    X_poly = poly.fit_transform(X)
    
    # Train model
    model = LinearRegression()
    model.fit(X_poly, y)
    
    # Save model and polynomial transformer
    with open('model.pkl', 'wb') as f:
        pickle.dump({'model': model, 'poly': poly}, f)
    
    print("Model trained and saved successfully!")
    return model, poly

if __name__ == '__main__':
    train_temperature_model()