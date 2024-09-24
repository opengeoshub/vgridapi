from flask import Flask, request, jsonify
from command_line_module import gzd_function, mgrsgrid_function  # Import your command line functions

app = Flask(__name__)

@app.route('/api/gzd', methods=['GET'])
def gzd_api():
    param1 = request.args.get('param1')  # Get query parameter
    param2 = request.args.get('param2')  # Get query parameter
    result = gzd_function(param1, param2)  # Call your function
    return jsonify({'result': result})  # Return JSON response

@app.route('/api/mgrsgrid', methods=['GET'])
def mgrsgrid_api():
    param = request.args.get('param')  # Get query parameter
    result = mgrsgrid_function(param)  # Call your function
    return jsonify({'result': result})  # Return JSON response

if __name__ == '__main__':
    app.run(debug=True)  # Run the Flask app
