from flask import Flask, jsonify, request, send_file, send_from_directory
from flask_cors import CORS
import redis
import numpy as np
import pickle
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import os
from datetime import datetime
import uuid

app = Flask(__name__)
CORS(app)

# Redis connection
redis_client = redis.Redis(
    host=os.environ.get('REDIS_HOST', 'localhost'),
    port=int(os.environ.get('REDIS_PORT', 6379)),
    decode_responses=True
)

# Create plots directory if it doesn't exist
PLOTS_DIR = 'plots'
os.makedirs(PLOTS_DIR, exist_ok=True)

# Load model
def load_model():
    try:
        with open('model.pkl', 'rb') as f:
            model_data = pickle.load(f)
        return model_data['model'], model_data['poly']
    except FileNotFoundError:
        return None, None

def generate_plot(predictions, month_days, filename):
    """Generate and save plot for given predictions"""
    model, poly = load_model()
    
    if model is None:
        return None
    
    # Generate predictions for all days
    days = np.linspace(1, 365, 365).reshape(-1, 1)
    X_poly = poly.transform(days)
    all_predictions = model.predict(X_poly)
    
    # Create plot
    plt.figure(figsize=(12, 6))
    plt.plot(days, all_predictions, 'b-', linewidth=2, label='Predicted Temperature')
    
    # Add monthly markers
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
              'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    month_temps = [predictions[i] for i in range(len(predictions))]
    
    plt.scatter(month_days, month_temps, c='red', s=100, zorder=5, label='Monthly Predictions')
    
    plt.xlabel('Day of Year', fontsize=12)
    plt.ylabel('Temperature (°C)', fontsize=12)
    plt.title('Annual Temperature Predictions', fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    
    # Save to file
    filepath = os.path.join(PLOTS_DIR, filename)
    plt.savefig(filepath, format='png', dpi=100)
    plt.close()
    
    return filename

@app.route('/predict', methods=['GET'])
def predict():
    model, poly = load_model()
    
    if model is None:
        return jsonify({'error': 'Model not trained. Run train_model.py first'}), 500
    
    # Predict for 12 months (mid-month days: 15, 45, 75, ...)
    months = ['January', 'February', 'March', 'April', 'May', 'June',
              'July', 'August', 'September', 'October', 'November', 'December']
    
    month_days = [15, 45, 75, 105, 135, 165, 195, 225, 255, 285, 315, 345]
    days = np.array(month_days).reshape(-1, 1)
    X_poly = poly.transform(days)
    predictions = model.predict(X_poly)
    
    # Create predictions dict
    predictions_dict = {}
    predictions_list = []
    for month, temp in zip(months, predictions):
        temp_rounded = round(float(temp), 2)
        predictions_dict[month] = temp_rounded
        predictions_list.append(temp_rounded)
    
    # Generate unique plot filename
    timestamp = datetime.now().isoformat()
    plot_id = str(uuid.uuid4())[:8]
    plot_filename = f"plot_{plot_id}.png"
    
    # Generate and save plot
    generate_plot(predictions_list, month_days, plot_filename)
    
    # Save to Redis with timestamp and plot filename
    redis_key = f"prediction:{timestamp}"
    prediction_data = {
        'predictions': predictions_dict,
        'plot_filename': plot_filename,
        'timestamp': timestamp
    }
    redis_client.setex(redis_key, 86400, json.dumps(prediction_data))  # Expire after 24 hours
    redis_client.lpush('prediction_history', redis_key)
    redis_client.ltrim('prediction_history', 0, 99)  # Keep last 100 predictions
    
    return jsonify({
        'predictions': predictions_dict,
        'timestamp': timestamp,
        'plot_filename': plot_filename
    })

@app.route('/history', methods=['GET'])
def get_history():
    history_keys = redis_client.lrange('prediction_history', 0, -1)
    history = []
    
    for key in history_keys:
        data = redis_client.get(key)
        if data:
            prediction_data = json.loads(data)
            timestamp = key.split(':')[1]
            history.append({
                'timestamp': timestamp,
                'predictions': prediction_data.get('predictions', {}),
                'plot_filename': prediction_data.get('plot_filename', '')
            })
    
    return jsonify({'history': history})

@app.route('/plot/', methods=['GET'])
def get_plot(filename):
    """Serve a specific plot file"""
    try:
        return send_from_directory(PLOTS_DIR, filename)
    except FileNotFoundError:
        return jsonify({'error': 'Plot not found'}), 404

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)