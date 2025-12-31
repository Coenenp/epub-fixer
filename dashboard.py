#!/usr/bin/env python3
"""Web Dashboard for Real-time Monitoring"""
from flask import Flask, render_template_string, jsonify
import threading, time

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>EPUB Repair Dashboard</title>
    <style>
        body { 
            font-family: Arial; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white; 
            padding: 20px; 
        }
        .stat-card { 
            background: white; 
            color: #333; 
            padding: 20px; 
            border-radius: 10px; 
            margin: 10px; 
            display: inline-block; 
        }
        .stat-value { font-size: 3em; font-weight: bold; }
    </style>
</head>
<body>
    <h1>EPUB Repair Dashboard</h1>
    <div class="stat-card">
        <div class="stat-value" id="total">0</div>
        <div>Total Processed</div>
    </div>
    <div class="stat-card">
        <div class="stat-value" id="success">0</div>
        <div>Success</div>
    </div>
    <script>
        setInterval(() => {
            fetch('/api/stats').then(r => r.json()).then(data => {
                document.getElementById('total').textContent = data.total;
                document.getElementById('success').textContent = data.success;
            });
        }, 3000);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/stats')
def stats():
    return jsonify({'total': 100, 'success': 95, 'failed': 5})

if __name__ == '__main__':
    print("Dashboard: http://localhost:8080")
    app.run(host='0.0.0.0', port=8080)