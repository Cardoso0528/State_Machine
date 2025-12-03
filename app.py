#!/usr/bin/env python3
"""
Flask Web Application for State Machine to Circuit Converter
"""
import os
import json
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
from pathlib import Path
import traceback

from agents.image_extractor import ImageExtractorAgent
from agents.truth_table_generator import TruthTableGeneratorAgent
from agents.kmap_equations import KMapEquationsAgent
from agents.circuit_generator import CircuitGeneratorAgent
from utils.digitaljs_renderer import DigitalJSRenderer

app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'output'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}

# Create necessary directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')


@app.route('/api/convert', methods=['POST'])
def convert():
    """Handle state machine image conversion"""
    try:
        # Check if file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload an image file.'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Get module name from request (optional)
        module_name = request.form.get('module_name', 'state_machine')
        
        # Initialize agents
        image_agent = ImageExtractorAgent()
        truth_table_agent = TruthTableGeneratorAgent()
        kmap_agent = KMapEquationsAgent()
        circuit_agent = CircuitGeneratorAgent()
        
        results = {
            'status': 'processing',
            'steps': []
        }
        
        # Step 1: Extract state machine
        results['steps'].append({'step': 1, 'name': 'Image Extraction', 'status': 'processing'})
        state_machine = image_agent.process(filepath)
        results['steps'][-1]['status'] = 'completed'
        results['steps'][-1]['details'] = {
            'states': len(state_machine.get('states', [])),
            'transitions': len(state_machine.get('transitions', []))
        }
        
        # Step 2: Generate truth table
        results['steps'].append({'step': 2, 'name': 'Truth Table Generation', 'status': 'processing'})
        truth_table = truth_table_agent.process(state_machine)
        results['steps'][-1]['status'] = 'completed'
        results['steps'][-1]['details'] = {
            'rows': len(truth_table.get('rows', []))
        }
        
        # Step 3: Generate K-map equations
        results['steps'].append({'step': 3, 'name': 'K-Map Equations', 'status': 'processing'})
        equations = kmap_agent.process(truth_table)
        results['steps'][-1]['status'] = 'completed'
        results['steps'][-1]['details'] = {
            'next_state_equations': len(equations.get('next_state_equations', {})),
            'output_equations': len(equations.get('output_equations', {}))
        }
        
        # Step 4: Generate circuit
        results['steps'].append({'step': 4, 'name': 'Circuit Generation', 'status': 'processing'})
        circuit_result = circuit_agent.process(equations, state_machine, module_name)
        results['steps'][-1]['status'] = 'completed'
        
        # Save outputs
        verilog_code_full = circuit_result["verilog_code"]
        verilog_code_clean = circuit_result["verilog_code_clean"]
        digitaljs_data = circuit_result["digitaljs_data"]
        
        # Generate HTML visualization
        renderer = DigitalJSRenderer()
        html_file = os.path.join(app.config['OUTPUT_FOLDER'], f'{module_name}.html')
        renderer.generate_html(digitaljs_data, verilog_code_full, verilog_code_clean, html_file)
        
        # Save full Verilog file (with documentation)
        verilog_file = os.path.join(app.config['OUTPUT_FOLDER'], f'{module_name}.v')
        with open(verilog_file, 'w') as f:
            f.write(verilog_code_full)
        
        # Save clean Verilog file (for DigitalJS)
        verilog_digitaljs_file = os.path.join(app.config['OUTPUT_FOLDER'], f'{module_name}_digitaljs.v')
        with open(verilog_digitaljs_file, 'w') as f:
            f.write(verilog_code_clean)
        
        results['status'] = 'completed'
        results['verilog_code'] = verilog_code_full
        results['html_file'] = f'/api/output/{module_name}.html'
        results['verilog_file'] = f'/api/output/{module_name}.v'
        results['verilog_digitaljs_file'] = f'/api/output/{module_name}_digitaljs.v'
        results['state_machine'] = state_machine
        results['truth_table'] = truth_table
        results['equations'] = equations
        
        return jsonify(results)
        
    except Exception as e:
        error_msg = str(e)
        if app.debug:
            error_msg += f"\n{traceback.format_exc()}"
        return jsonify({
            'status': 'error',
            'error': error_msg,
            'steps': results.get('steps', [])
        }), 500


@app.route('/api/output/<filename>')
def output_file(filename):
    """Serve output files"""
    filepath = os.path.join(app.config['OUTPUT_FOLDER'], filename)
    if os.path.exists(filepath):
        return send_file(filepath)
    return jsonify({'error': 'File not found'}), 404


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'State Machine to Circuit Converter API is running'})


if __name__ == '__main__':
    print("=" * 60)
    print("State Machine to Circuit Converter Web Server")
    print("=" * 60)
    print("Starting server on http://127.0.0.1:5000")
    print("Open your browser and navigate to the URL above")
    print("=" * 60)
    app.run(debug=True, host='127.0.0.1', port=5000)

