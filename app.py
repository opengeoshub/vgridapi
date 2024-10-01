from flask import Flask, request, jsonify
from vgrid.vcode.vcode import vcode2geojson, vcode2bbox, latlon2vcode  # Import your command line functions

from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

@app.route('/api/vcode2geojson', methods=['GET'])
def vcode2geojson_api():
    vcode = request.args.get('vcode')  
    result = vcode2geojson(vcode)  
    # return jsonify({'vcode2geojson': result})  
    return result  

@app.route('/api/vcode2bbox', methods=['GET'])
def vcode2bbox_api():
    vcode = request.args.get('vcode')  
    result = vcode2bbox(vcode)  
    # return jsonify({'vcode2geojson': result})  
    return result  

@app.route('/api/latlon2vcode', methods=['GET'])
def latlon2vcode_api():
    """Convert latitude, longitude, and zoom level to vcode."""
    latlonzoom = request.args.get('latlonzoom')  # Get the latlonzoom parameter

    if not latlonzoom:
        return jsonify({'error': 'latlonzoom parameter is required'}), 400

    try:
        # Split the input into lat, lon, and zoom
        lat, lon, zoom = map(float, latlonzoom.split(','))
        # Convert zoom to int
        zoom = int(zoom)
    except ValueError:
        return jsonify({'error': 'Invalid format. Use: latlonzoom=latitude,longitude,zoom'}), 400

    # Call the latlon2vcode function
    try:
        result = latlon2vcode(lat, lon, zoom)
        return jsonify({'vcode': result})  # Return JSON response
    except Exception as e:
        return jsonify({'error': str(e)}), 500  # Handle errors gracefully


if __name__ == '__main__':
    app.run(debug=True)  # Run the Flask app
