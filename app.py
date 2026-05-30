import os
import json
import time
import urllib.request
from flask import Flask, jsonify, send_from_directory, render_template, request

# === CONFIGURATION ===
THINGSBOARD_AUTH_HEADER_VALUE = "ApiKey tb_oP7lUUK1kIvmlIcr59Hk6DPnc9OgtbuHMx3bOsmg7dD8Kex9mv1xzaEBBsw7ZRg5Qpwy0-jdTKK6lN0OK6HN5A"
# ===================

app = Flask(__name__)
DATA_DIR = 'cleaned_data'

# GLOBAL IN-MEMORY SERVER CACHE (Speeds up concurrent requests)
TELEMETRY_CACHE = {}
CACHE_EXPIRY_SECONDS = 120 # Cache data for 2 minutes

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/files')
def list_files():
    if not os.path.exists(DATA_DIR):
        return jsonify([])
    files = [f for f in os.listdir(DATA_DIR) if f.endswith('.json')]
    files.sort()
    return jsonify(files)

@app.route('/api/data/<path:filename>')
def get_data(filename):
    return send_from_directory(DATA_DIR, filename)

@app.route('/<location_name>_detailed_page')
def detailed_page(location_name):
    device_id = request.args.get('device_id')
    return render_template('detailed_page.html', location_name=location_name, device_id=device_id)

@app.route('/api/telemetry/<device_id>')
def get_telemetry(device_id):
    try:
        now = time.time()
        
        # 1. Check Server Cache first
        if device_id in TELEMETRY_CACHE:
            cached_data, timestamp = TELEMETRY_CACHE[device_id]
            if now - timestamp < CACHE_EXPIRY_SECONDS:
                return jsonify(cached_data)

        # 2. CRITICAL SPEED FIX: Fetch exactly 24 Hours (Not 30 Days)
        end_ts = int(now * 1000)
        start_ts = end_ts - (24 * 60 * 60 * 1000)
        
        keys_list = [
            "status", "EM1_ENERGY", "EM1_FREQUENCY", "PUMP1_STATUS", "PUMP2_STATUS", "EM1_R_PF", 
            "EM1_Y_PF", "EM2_B_PF", "EM1_B_PF", "EM2_Y_PF", "EM3_B_PF", "EM2_R_PF", "EM3_R_PF", 
            "EM3_Y_PF", "EM1_APPARENT_POWER", "EM1_AVG_LL_VOLTAGE", "EM1_BR_VOLTAGE", "EM1_YB_VOLTAGE", 
            "EM1_RY_VOLTAGE", "EM1_AVG_CURRENT", "EM1_R_CURRENT", "EM1_REACTIVE_POWER", "EM2_AVG_CURRENT", 
            "EM1_AVG_PF", "EM2_AVG_LL_VOLTAGE", "EM2_ACTIVE_POWER", "EM2_APPARENT_POWER", "EM1_B_CURRENT", 
            "EM1_Y_CURRENT", "EM2_B_CURRENT", "EM2_BR_VOLTAGE", "EM2_RY_VOLTAGE", "EM2_Y_CURRENT", 
            "EM2_ENERGY", "EM2_YB_VOLTAGE", "EM2_R_CURRENT", "EM2_AVG_PF", "EM2_REACTIVE_POWER", 
            "EM2_FREQUENCY", "EM1_ACTIVE_POWER", "EM3_ACTIVE_POWER", "EM3_APPARENT_POWER", "EM3_AVG_CURRENT", 
            "EM3_AVG_LL_VOLTAGE", "EM3_AVG_PF", "EM3_B_CURRENT", "EM3_BR_VOLTAGE", "EM3_ENERGY", 
            "EM3_FREQUENCY", "EM3_R_CURRENT", "EM3_REACTIVE_POWER", "EM3_RY_VOLTAGE", "EM3_Y_CURRENT", 
            "EM3_YB_VOLTAGE", "PUMP3_STATUS", "EM1_B_ACTIVE_POWER", "EM1_R_ACTIVE_POWER", "EM1_Y_ACTIVE_POWER", 
            "EM1_RUN_HOURS", "EM2_B_ACTIVE_POWER", "EM2_R_ACTIVE_POWER", "EM2_Y_ACTIVE_POWER", "EM2_RUN_HOURS", 
            "EM3_B_ACTIVE_POWER", "EM3_R_ACTIVE_POWER", "EM3_Y_ACTIVE_POWER", "EM3_RUN_HOURS", "EM4_AVG_CURRENT", 
            "EM4_AVG_PF", "PUMP4_STATUS", "EM4_AVG_LL_VOLTAGE", "EM4_B_ACTIVE_POWER", "EM4_B_CURRENT", 
            "EM4_BR_VOLTAGE", "EM4_R_ACTIVE_POWER", "EM4_R_CURRENT", "EM4_RY_VOLTAGE", "EM4_Y_ACTIVE_POWER", 
            "EM4_Y_CURRENT", "EM4_YB_VOLTAGE", "EM4_ENERGY", "EM4_FREQUENCY", "EM4_R_PF", "EM4_ACTIVE_POWER", 
            "EM4_APPARENT_POWER", "EM4_REACTIVE_POWER", "EM4_Y_PF", "PUMP5_STATUS", "EM5_AVG_LL_VOLTAGE", 
            "EM5_B_ACTIVE_POWER", "EM5_B_CURRENT", "EM5_BR_VOLTAGE", "EM5_R_ACTIVE_POWER", "EM5_R_CURRENT", 
            "EM5_RY_VOLTAGE", "EM5_Y_ACTIVE_POWER", "EM5_Y_CURRENT", "EM5_YB_VOLTAGE", "EM5_AVG_PF", "EM5_ENERGY", 
            "EM5_FREQUENCY", "EM5_R_PF", "EM5_ACTIVE_POWER", "EM5_APPARENT_POWER", "EM5_REACTIVE_POWER", 
            "EM5_Y_PF", "EM5_RUN_HOURS", "EM4_B_PF", "EM4_RUN_HOURS", "EM5_AVG_CURRENT", "EM5_B_PF", 
            "EM6_AVG_CURRENT", "PUMP6_STATUS", "EM6_AVG_PF", "EM6_AVG_LL_VOLTAGE", "EM6_B_ACTIVE_POWER", 
            "EM6_B_CURRENT", "EM6_B_PF", "EM6_BR_VOLTAGE", "EM6_ENERGY", "EM6_FREQUENCY", "EM6_R_ACTIVE_POWER", 
            "EM6_R_CURRENT", "EM6_R_PF", "EM6_RY_VOLTAGE", "EM6_ACTIVE_POWER", "EM6_APPARENT_POWER", 
            "EM6_REACTIVE_POWER", "EM6_Y_ACTIVE_POWER", "EM6_Y_CURRENT", "EM6_Y_PF", "EM6_YB_VOLTAGE", 
            "EM6_RUN_HOURS"
        ]
        
        keys_param = "%2C".join(keys_list)
        url = f"http://164.52.219.63:8080/api/plugins/telemetry/DEVICE/{device_id}/values/timeseries?keys={keys_param}&startTs={start_ts}&endTs={end_ts}&limit=50000&agg=NONE"
        
        req = urllib.request.Request(url)
        req.add_header('Content-Type', 'application/json')
        req.add_header('X-Authorization', THINGSBOARD_AUTH_HEADER_VALUE)
        
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))
            
            # 3. Store in Server Cache before returning
            TELEMETRY_CACHE[device_id] = (data, now)
            return jsonify(data)
            
    except urllib.error.HTTPError as e:
        try: error_details = e.read().decode('utf-8')
        except: error_details = "No details provided."
        if e.code == 401: return jsonify({"error": f"401 Unauthorized. Details: {error_details}"}), 401
        return jsonify({"error": f"ThingsBoard HTTP Error {e.code}: {error_details}"}), e.code
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    if not os.path.exists(DATA_DIR): os.makedirs(DATA_DIR)
    if not os.path.exists('templates'): os.makedirs('templates')
    print("Starting server... Go to http://127.0.0.1:5000 in your browser.")
    app.run(debug=True, host='0.0.0.0', port=5000)