from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import datetime, timedelta
import json

app = Flask(__name__, static_folder='static')
CORS(app)

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/forecast', methods=['POST'])
def forecast():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'ファイルがアップロードされていません'}), 400

        file = request.files['file']
        forecast_periods = int(request.form.get('periods', 7))

        df = pd.read_csv(file)

        if 'date' not in df.columns or 'sales' not in df.columns:
            return jsonify({'error': 'CSVファイルには"date"と"sales"の列が必要です'}), 400

        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        df = df.reset_index(drop=True)

        moving_avg_forecast = calculate_moving_average_forecast(df, forecast_periods)
        linear_forecast = calculate_linear_regression_forecast(df, forecast_periods)

        historical_data = df[['date', 'sales']].to_dict('records')
        for item in historical_data:
            item['date'] = item['date'].strftime('%Y-%m-%d')

        result = {
            'historical': historical_data,
            'forecast': {
                'moving_average': moving_avg_forecast,
                'linear_regression': linear_forecast
            },
            'statistics': calculate_statistics(df)
        }

        return jsonify(result)

    except Exception as e:
        return jsonify({'error': f'エラーが発生しました: {str(e)}'}), 500

def calculate_moving_average_forecast(df, periods, window=7):
    sales_data = df['sales'].values
    last_date = df['date'].iloc[-1]

    moving_avg = np.convolve(sales_data, np.ones(window)/window, mode='valid')
    forecast_value = moving_avg[-1] if len(moving_avg) > 0 else sales_data.mean()

    forecasts = []
    for i in range(1, periods + 1):
        forecast_date = last_date + timedelta(days=i)
        forecasts.append({
            'date': forecast_date.strftime('%Y-%m-%d'),
            'sales': round(float(forecast_value), 2)
        })

    return forecasts

def calculate_linear_regression_forecast(df, periods):
    X = np.arange(len(df)).reshape(-1, 1)
    y = df['sales'].values

    model = LinearRegression()
    model.fit(X, y)

    last_date = df['date'].iloc[-1]
    future_X = np.arange(len(df), len(df) + periods).reshape(-1, 1)
    predictions = model.predict(future_X)

    forecasts = []
    for i, pred in enumerate(predictions, 1):
        forecast_date = last_date + timedelta(days=i)
        forecasts.append({
            'date': forecast_date.strftime('%Y-%m-%d'),
            'sales': round(float(max(0, pred)), 2)
        })

    return forecasts

def calculate_statistics(df):
    sales = df['sales']
    return {
        'mean': round(float(sales.mean()), 2),
        'median': round(float(sales.median()), 2),
        'std': round(float(sales.std()), 2),
        'min': round(float(sales.min()), 2),
        'max': round(float(sales.max()), 2),
        'total_days': len(df)
    }

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
