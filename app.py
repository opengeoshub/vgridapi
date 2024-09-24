from flask import Flask, request, jsonify
from vgrid.vcode.vcode import vcode2geojson, vcode2bbox  # Import your command line functions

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

if __name__ == '__main__':
    app.run(debug=True)  # Run the Flask app
