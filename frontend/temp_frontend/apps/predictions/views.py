from django.shortcuts import render
from django.conf import settings
import requests
import matplotlib.pyplot as plt
import requests
import matplotlib
matplotlib.use('Agg')  # Required for non-interactive/server use
from io import BytesIO          # ← ADD THIS LINE
import base64

def home(request):
    context = {
        'predictions': None,
        'error': None,
        'plot_base64': None,    # ← NEW
        'timestamp': None
    }
    
    if request.method == 'POST':
        try:
            response = requests.get(f"{settings.BACKEND_URL}/predict", timeout=10)
            if response.status_code == 200:
                data = response.json()
                predictions = data.get('predictions', {})
                context['predictions'] = predictions
                context['timestamp'] = data.get('timestamp', '')

                # ── Generate temperature curve plot ──
                months = list(predictions.keys())          # e.g. ['Jan', 'Feb', ...]
                temps = list(predictions.values())         # e.g. [5.2, 7.1, ...]

                fig, ax = plt.subplots(figsize=(10, 5), dpi=100)
                ax.plot(months, temps, marker='o', color='#e53e3e', linewidth=2.5)
                ax.set_title('Monthly Temperature Predictions', fontsize=14, pad=15)
                ax.set_xlabel('Month', fontsize=12)
                ax.set_ylabel('Temperature (°C)', fontsize=12)
                ax.grid(True, linestyle='--', alpha=0.7)
                
                # Nice touches for temperature feel
                ax.axhline(y=0, color='gray', linestyle='-', alpha=0.3)
                
                plt.tight_layout()

                # Convert to base64
                buffer = BytesIO()
                fig.savefig(buffer, format='png', bbox_inches='tight')
                buffer.seek(0)
                image_png = buffer.getvalue()
                buffer.close()
                
                plot_base64 = base64.b64encode(image_png).decode('utf-8')
                context['plot_base64'] = plot_base64
                
                plt.close(fig)  # Critical: prevents memory leak in long-running server

            else:
                context['error'] = 'Backend prediction failed'
        except Exception as e:
            context['error'] = f'Connection/Prediction error: {str(e)}'
    
    return render(request, 'predictions/home.html', context)

def history(request):
    context = {
        'history': [],
        'error': None
    }
    
    if request.method == 'POST':
        try:
            response = requests.get(f"{settings.BACKEND_URL}/history", timeout=10)
            if response.status_code == 200:
                data = response.json()
                history_items = data.get('history', [])
                # Add plot URLs to history items
                for item in history_items:
                    plot_filename = item.get('plot_filename', '')
                    if plot_filename:
                        item['plot_url'] = f"http://localhost:5000/plot/{plot_filename}"
                context['history'] = history_items
            else:
                context['error'] = 'Failed to retrieve history'
        except requests.exceptions.RequestException as e:
            context['error'] = f'Error connecting to backend: {str(e)}'
    
    return render(request, 'predictions/history.html', context)


