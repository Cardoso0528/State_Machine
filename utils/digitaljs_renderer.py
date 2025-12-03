"""
DigitalJS Renderer
Converts Verilog/circuit data to DigitalJS format for visualization
"""
import json
import os
import re
import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional


class DigitalJSRenderer:
    """Renderer for DigitalJS circuit visualization"""
    
    def __init__(self):
        """Initialize DigitalJS Renderer"""
        self.project_root = Path(__file__).resolve().parent.parent
        self.digitaljs_vendor_dir = self.project_root / "static" / "vendor" / "digitaljs"
    
    def convert_to_digitaljs(
        self, 
        verilog_code: str, 
        equations: Dict[str, Any],
        state_machine: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Convert Verilog code and equations to DigitalJS format
        
        Args:
            verilog_code: Verilog code string
            equations: Boolean equations dictionary
            state_machine: State machine description
            
        Returns:
            DigitalJS circuit JSON representation
        """
        # Parse Verilog to extract circuit structure
        circuit_data = self._parse_verilog(verilog_code)
        
        # Build DigitalJS circuit representation
        digitaljs_circuit = self._build_digitaljs_circuit(
            circuit_data, 
            equations, 
            state_machine
        )
        
        return digitaljs_circuit
    
    def _parse_verilog(self, verilog_code: str) -> Dict[str, Any]:
        """Parse Verilog code to extract circuit information"""
        # Extract module name
        module_match = re.search(r'module\s+(\w+)', verilog_code)
        module_name = module_match.group(1) if module_match else "circuit"
        
        # Extract inputs
        inputs = []
        input_matches = re.findall(r'input\s+(?:wire\s+)?(?:\[.*?\]\s+)?(\w+)', verilog_code)
        inputs.extend(input_matches)
        
        # Extract outputs
        outputs = []
        output_matches = re.findall(r'output\s+(?:wire\s+)?(?:\[.*?\]\s+)?(\w+)', verilog_code)
        outputs.extend(output_matches)
        
        # Extract wires
        wires = []
        wire_matches = re.findall(r'wire\s+(?:\[.*?\]\s+)?(\w+)', verilog_code)
        wires.extend(wire_matches)
        
        # Extract assignments
        assignments = []
        assign_matches = re.findall(r'assign\s+(\w+)\s*=\s*([^;]+);', verilog_code)
        for left, right in assign_matches:
            assignments.append({
                "left": left.strip(),
                "right": right.strip()
            })
        
        return {
            "module_name": module_name,
            "inputs": list(set(inputs)),
            "outputs": list(set(outputs)),
            "wires": list(set(wires)),
            "assignments": assignments
        }
    
    def _build_digitaljs_circuit(
        self,
        circuit_data: Dict[str, Any],
        equations: Dict[str, Any],
        state_machine: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Build DigitalJS circuit JSON structure"""
        # DigitalJS uses a specific format for circuit representation
        # This is a simplified version - can be enhanced
        
        components = []
        connections = []
        node_id = 0
        
        # Create input nodes
        input_nodes = {}
        for inp in circuit_data["inputs"]:
            input_nodes[inp] = node_id
            components.append({
                "id": node_id,
                "type": "Input",
                "name": inp,
                "x": 50,
                "y": 50 + len(input_nodes) * 100
            })
            node_id += 1
        
        # Create output nodes
        output_nodes = {}
        for out in circuit_data["outputs"]:
            output_nodes[out] = node_id
            components.append({
                "id": node_id,
                "type": "Output",
                "name": out,
                "x": 500,
                "y": 50 + len(output_nodes) * 100
            })
            node_id += 1
        
        # Create logic gates based on equations
        # This is a simplified representation
        # In a full implementation, we'd parse the equations and create
        # appropriate AND, OR, NOT gates
        
        return {
            "version": "1.0",
            "components": components,
            "connections": connections,
            "metadata": {
                "module_name": circuit_data["module_name"],
                "verilog_code": circuit_data
            }
        }
    
    def generate_html(
        self, 
        digitaljs_data: Dict[str, Any], 
        verilog_code_display: str,
        verilog_code_synthesis: str,
        output_path: str = "circuit.html"
    ) -> str:
        """
        Generate HTML file with DigitalJS visualization
        
        Args:
            digitaljs_data: DigitalJS circuit data
            verilog_code_display: Verilog code to display (with explanations)
            verilog_code_synthesis: Clean Verilog code for synthesis (no markdown)
            output_path: Path to save HTML file
            
        Returns:
            Path to generated HTML file
        """
        output_path = os.path.abspath(output_path)
        output_dir = os.path.dirname(output_path)
        local_assets_rel = self._prepare_digitaljs_assets(output_path)
        
        # Escape Verilog code for JavaScript
        verilog_synthesis_js = json.dumps(verilog_code_synthesis)
        digitaljs_sources_list = [
            "https://unpkg.com/digitaljs@0.7.1/dist/main.js",
            "https://cdn.jsdelivr.net/npm/digitaljs@0.7.1/dist/main.js",
            "https://unpkg.com/digitaljs@0.7.0/dist/main.js",
            "https://cdn.jsdelivr.net/npm/digitaljs@0.7.0/dist/main.js",
        ]
        if local_assets_rel:
            digitaljs_sources_list.append(f"{local_assets_rel}/main.js")
        digitaljs_sources = json.dumps(digitaljs_sources_list)
        
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Digital Circuit Visualization</title>
    <!-- JointJS and dependencies -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.6.0/jquery.min.js" integrity="sha512-894YE6QWD5I59HgZOGReFYm4dnWc1Qt5NtvYSaNcOP+u1T9qYdvdihz0PPSiiqn/+/3e7Jo4EaG7TubfWGUrMQ==" crossorigin="anonymous" referrerpolicy="no-referrer"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/lodash.js/4.17.21/lodash.min.js" integrity="sha512-WFN04846sdKMIP5LKNphMaWzU7YpMyCU245etK3g/2ARYbPK9Ub18eG+ljU96qKRCWh+quCY7yefSmlkQw1ANQ==" crossorigin="anonymous" referrerpolicy="no-referrer"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/backbone.js/1.4.0/backbone-min.js" integrity="sha512-RPGfzwKBX/7a1jHWwLqZG1VX85rGaKv9xGTwNtj2jZJVdRsNFf0RqJMD2+D6LhjPW+kKKFaQwvCRJGMJwGzeFQ==" crossorigin="anonymous" referrerpolicy="no-referrer"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/jointjs/3.6.2/joint.min.css" integrity="sha512-nnTL8aQa3TsrqKKNNsRY9n2C1y7Pb9V2E0W3F7q3Zb1FW9zO/qs8HS1PqSPfN9FGWWiV7FWs4FZiqZqGX8TsQ==" crossorigin="anonymous" referrerpolicy="no-referrer"/>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/jointjs/3.6.2/joint.min.js" integrity="sha512-4qQFLxdL0fBr3N1H3f6TgV6LXfJC2x8LmrZGQvj0qJv4gXQlJY/5QbKBLxBFQrH4HphYLdJJ4QwP8bv6F8JyMQ==" crossorigin="anonymous" referrerpolicy="no-referrer"></script>
    
    <!-- DigitalJS with multiple CDN fallback options -->
    <script>
        // Function to load script with fallback
        function loadScriptWithFallback(urls, callback) {{
            let index = 0;
            
            function tryLoad() {{
                if (index >= urls.length) {{
                    callback(false);
                    return;
                }}
                
                const script = document.createElement('script');
                script.src = urls[index];
                script.crossOrigin = "anonymous";
                
                script.onload = function() {{
                    console.log('✓ Successfully loaded DigitalJS from:', urls[index]);
                    callback(true);
                }};
                
                script.onerror = function() {{
                    console.warn('✗ Failed to load from:', urls[index]);
                    index++;
                    tryLoad();
                }};
                
                document.head.appendChild(script);
            }}
            
            tryLoad();
        }}
        
        // Try multiple CDN sources for DigitalJS
        const digitaljsSources = {digitaljs_sources};
        
        function getDigitalJS() {{
            return window.DigitalJS || window.digitaljs || null;
        }}
        
        let digitaljsLoaded = false;
        
        loadScriptWithFallback(digitaljsSources, function(success) {{
            digitaljsLoaded = success;
            if (!success) {{
                console.error('Failed to load DigitalJS from all CDN sources');
            }}
        }});
    </script>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 2px solid #4CAF50;
            padding-bottom: 10px;
        }}
        .circuit-container {{
            border: 1px solid #ddd;
            border-radius: 4px;
            padding: 20px;
            margin: 20px 0;
            background: #fafafa;
            min-height: 400px;
            overflow: auto;
        }}
        .verilog-container {{
            background: #f8f8f8;
            border: 1px solid #ddd;
            border-radius: 4px;
            padding: 15px;
            margin: 20px 0;
        }}
        .verilog-code {{
            font-family: 'Courier New', monospace;
            font-size: 12px;
            white-space: pre-wrap;
            overflow-x: auto;
            background: #2d2d2d;
            color: #f8f8f8;
            padding: 15px;
            border-radius: 4px;
        }}
        .info {{
            background: #e3f2fd;
            border-left: 4px solid #2196F3;
            padding: 10px;
            margin: 10px 0;
        }}
        .error {{
            background: #ffebee;
            border-left: 4px solid #f44336;
            padding: 10px;
            margin: 10px 0;
            color: #c62828;
        }}
        #circuit {{
            width: 100%;
            height: 700px;
            border: 2px solid #ddd;
            border-radius: 8px;
            background: white;
            position: relative;
        }}
        #paper {{
            width: 100%;
            height: 100%;
        }}
        .circuit-controls {{
            margin: 15px 0;
            padding: 10px;
            background: #f8f9fa;
            border-radius: 6px;
            display: flex;
            gap: 10px;
            align-items: center;
        }}
        .btn {{
            padding: 8px 16px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-weight: 600;
        }}
        .btn:hover {{
            background: #764ba2;
        }}
        .btn-success {{
            background: #28a745;
        }}
        .btn-success:hover {{
            background: #218838;
        }}
        .btn-danger {{
            background: #dc3545;
        }}
        .btn-danger:hover {{
            background: #c82333;
        }}
        .status {{
            margin-left: auto;
            padding: 8px 12px;
            border-radius: 4px;
            font-weight: 600;
        }}
        .status.running {{
            background: #d4edda;
            color: #155724;
        }}
        .status.stopped {{
            background: #f8d7da;
            color: #721c24;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Digital Circuit Visualization</h1>
        
        <div class="info">
            <strong>Module:</strong> {digitaljs_data.get('metadata', {}).get('module_name', 'Unknown')}
        </div>
        
        <div class="circuit-container">
            <div class="circuit-controls">
                <button class="btn btn-success" id="startBtn" onclick="startCircuit()">▶ Start Simulation</button>
                <button class="btn btn-danger" id="stopBtn" onclick="stopCircuit()">⏸ Stop</button>
                <button class="btn" onclick="resetCircuit()">🔄 Reset</button>
                <button class="btn" onclick="zoomIn()">🔍+ Zoom In</button>
                <button class="btn" onclick="zoomOut()">🔍- Zoom Out</button>
                <button class="btn" onclick="fitToScreen()">📐 Fit Screen</button>
                <div class="status stopped" id="status">⏸ Stopped</div>
            </div>
            <div id="circuit">
                <div id="paper"></div>
            </div>
        </div>
        
        <div class="verilog-container">
            <h2>Verilog Code</h2>
            <pre class="verilog-code"><code>{self._escape_html(verilog_code_display)}</code></pre>
        </div>
    </div>
    
    <script>
        const verilogCode = {verilog_synthesis_js};
        let circuit = null;
        let paper = null;
        let circuitRunning = false;
        
        async function synthesizeAndRender() {{
            try {{
                // Check if DigitalJS is loaded
                const DigitalJS = getDigitalJS();
                if (!DigitalJS) {{
                    throw new Error('DigitalJS library is not loaded. Please refresh the page.');
                }}
                
                // Check for required dependencies
                if (typeof $ === 'undefined') throw new Error('jQuery not loaded');
                if (typeof _ === 'undefined') throw new Error('Lodash not loaded');
                if (typeof Backbone === 'undefined') throw new Error('Backbone not loaded');
                if (typeof joint === 'undefined') throw new Error('JointJS not loaded');
                
                console.log('✓ All dependencies loaded successfully');
                console.log('DigitalJS version:', DigitalJS.version || 'unknown');
                console.log('Starting Verilog synthesis...');
                
                // Show loading message
                document.getElementById('paper').innerHTML = `
                    <div style="padding: 40px; text-align: center;">
                        <div style="display: inline-block; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                            <div style="font-size: 48px; margin-bottom: 20px;">⚙️</div>
                            <h3 style="margin: 0; color: #667eea;">Synthesizing Circuit...</h3>
                            <p style="color: #666; margin-top: 10px;">This may take a few moments</p>
                        </div>
                    </div>
                `;
                
                // Synthesize Verilog to circuit JSON using yosys2digitaljs
                const circuitData = await DigitalJS.yosys2digitaljs(verilogCode, {{
                    optimize: true,
                    fsm: 'yes',
                    fsmExpand: true
                }});
                
                console.log('✓ Synthesis complete, creating circuit...');
                
                // Create DigitalJS circuit with browser sync engine
                circuit = new DigitalJS.Circuit(circuitData, {{
                    engine: new DigitalJS.engines.BrowserSynchEngine()
                }});
                
                // Clear loading message
                document.getElementById('paper').innerHTML = '';
                
                // Get paper element and display circuit
                const paperElement = document.getElementById('paper');
                paper = circuit.displayOn(paperElement);
                
                // Set initial zoom and position
                paper.scale(0.8, 0.8);
                paper.translate(50, 50);
                
                // Add event listeners for interactive elements
                circuit.on('changeRunning', function(running) {{
                    circuitRunning = running;
                    updateStatus(running);
                }});
                
                console.log('✓ Circuit synthesized and rendered successfully!');
                document.getElementById('circuit').classList.remove('error');
                
            }} catch (error) {{
                console.error('✗ Error synthesizing circuit:', error);
                
                let errorMsg = error.message || 'Unknown error';
                let troubleshooting = '';
                
                if (errorMsg.includes('not loaded') || errorMsg.includes('undefined') || errorMsg.includes('DigitalJS')) {{
                    troubleshooting = `
                        <div class="info" style="margin-top: 15px; background: #fff3cd; border-left-color: #ffc107;">
                            <h4>📡 Library Loading Issue</h4>
                            <p>One or more required libraries failed to load from CDN.</p>
                            <p style="margin-top: 10px;"><strong>Possible causes:</strong></p>
                            <ul style="text-align: left; display: inline-block; margin: 10px 20px;">
                                <li>Slow or unstable internet connection</li>
                                <li>CDN servers temporarily unavailable</li>
                                <li>Browser extensions blocking external scripts</li>
                                <li>Corporate firewall or proxy restrictions</li>
                            </ul>
                            <p style="margin-top: 15px;"><strong>Solutions:</strong></p>
                            <ol style="text-align: left; display: inline-block; margin: 10px 20px;">
                                <li>Refresh the page and wait 5-10 seconds for all libraries to load</li>
                                <li>Check browser console (F12) for specific loading errors</li>
                                <li>Temporarily disable browser extensions (especially ad blockers)</li>
                                <li>Try a different browser or incognito/private mode</li>
                                <li>Connect to a different network if possible</li>
                            </ol>
                        </div>
                    `;
                }} else {{
                    troubleshooting = `
                        <div class="info" style="margin-top: 15px; background: #e3f2fd; border-left-color: #2196F3;">
                            <h4>⚙️ Synthesis Issue</h4>
                            <p>The Verilog code contains constructs that cannot be visualized.</p>
                            <p style="margin-top: 10px;"><strong>Common issues:</strong></p>
                            <ul style="text-align: left; display: inline-block; margin: 10px 20px;">
                                <li>Always blocks (DigitalJS prefers assign statements)</li>
                                <li>Complex sequential logic or state machines</li>
                                <li>Unsupported Verilog language features</li>
                                <li>Timing constructs (#delay, @posedge, etc.)</li>
                            </ul>
                            <p style="margin-top: 15px;"><strong>✓ Good news:</strong> The Verilog code below is still valid and can be used in professional synthesis tools like Quartus, Vivado, or Yosys.</p>
                        </div>
                    `;
                }}
                
                document.getElementById('paper').innerHTML = `
                    <div style="padding: 20px; text-align: center;">
                        <div class="error">
                            <h3>⚠ Circuit Visualization Error</h3>
                            <p><strong>Error:</strong> ${{errorMsg}}</p>
                            ${{troubleshooting}}
                        </div>
                    </div>
                `;
            }}
        }}
        
        function startCircuit() {{
            if (circuit && !circuitRunning) {{
                circuit.start();
                updateStatus(true);
            }}
        }}
        
        function stopCircuit() {{
            if (circuit && circuitRunning) {{
                circuit.stop();
                updateStatus(false);
            }}
        }}
        
        function resetCircuit() {{
            if (circuit) {{
                circuit.stop();
                circuit.reset();
                updateStatus(false);
            }}
        }}
        
        function zoomIn() {{
            if (paper) {{
                const scale = paper.scale();
                paper.scale(scale.sx * 1.2, scale.sy * 1.2);
            }}
        }}
        
        function zoomOut() {{
            if (paper) {{
                const scale = paper.scale();
                paper.scale(scale.sx * 0.8, scale.sy * 0.8);
            }}
        }}
        
        function fitToScreen() {{
            if (paper) {{
                paper.scaleContentToFit({{ padding: 20 }});
            }}
        }}
        
        function updateStatus(running) {{
            const statusDiv = document.getElementById('status');
            if (running) {{
                statusDiv.textContent = '▶ Running';
                statusDiv.className = 'status running';
            }} else {{
                statusDiv.textContent = '⏸ Stopped';
                statusDiv.className = 'status stopped';
            }}
        }}
        
        // Initialize when page loads
        window.addEventListener('load', function() {{
            // Wait for all libraries to load with progressive timeout
            console.log('Page loaded, checking for libraries...');
            
            function checkLibraries() {{
                console.log('jQuery:', typeof $ !== 'undefined' ? '✓ loaded' : '✗ missing');
                console.log('Lodash:', typeof _ !== 'undefined' ? '✓ loaded' : '✗ missing');
                console.log('Backbone:', typeof Backbone !== 'undefined' ? '✓ loaded' : '✗ missing');
                console.log('JointJS:', typeof joint !== 'undefined' ? '✓ loaded' : '✗ missing');
                console.log('DigitalJS:', getDigitalJS() ? '✓ loaded' : '✗ missing');
            }}
            
            checkLibraries();
            
            // Wait for DigitalJS with multiple retries
            let attempts = 0;
            const maxAttempts = 10;
            const checkInterval = 500;
            
            function waitForDigitalJS() {{
                attempts++;
                
                if (getDigitalJS()) {{
                    console.log('✓ All libraries loaded successfully');
                    checkLibraries();
                    synthesizeAndRender();
                }} else if (attempts >= maxAttempts) {{
                    console.error('✗ Failed to load DigitalJS after multiple attempts');
                    document.getElementById('paper').innerHTML = `
                        <div style="padding: 20px; text-align: center;">
                            <div class="error">
                                <h3>⚠ Library Loading Error</h3>
                                <p><strong>DigitalJS library failed to load from all CDN sources.</strong></p>
                                <p style="margin-top: 15px;">Troubleshooting steps:</p>
                                <ol style="text-align: left; display: inline-block; margin: 15px 20px; line-height: 1.8;">
                                    <li><strong>Check Internet Connection:</strong> Ensure you have a stable internet connection</li>
                                    <li><strong>Disable Ad Blockers:</strong> Some ad blockers may block CDN content</li>
                                    <li><strong>Try Different Network:</strong> Corporate networks might block CDN access</li>
                                    <li><strong>Refresh Page:</strong> Press Ctrl+R (Windows) or Cmd+R (Mac)</li>
                                    <li><strong>Clear Cache:</strong> Try clearing browser cache and reloading</li>
                                    <li><strong>Try Different Browser:</strong> Test in Chrome, Firefox, or Edge</li>
                                </ol>
                                <div style="background: #e3f2fd; padding: 15px; margin-top: 20px; border-radius: 6px; text-align: left;">
                                    <h4 style="margin-top: 0;">📝 Note:</h4>
                                    <p>The Verilog code below is still valid and can be:</p>
                                    <ul style="margin: 10px 20px;">
                                        <li>Downloaded and used in synthesis tools (Quartus, Vivado, etc.)</li>
                                        <li>Simulated using ModelSim or other simulators</li>
                                        <li>Tested on FPGA hardware</li>
                                    </ul>
                                </div>
                            </div>
                        </div>
                    `;
                }} else {{
                    console.log(`⏳ Waiting for DigitalJS... (attempt ${{attempts}}/${{maxAttempts}})`);
                    setTimeout(waitForDigitalJS, checkInterval);
                }}
            }}
            
            // Start waiting for libraries
            setTimeout(waitForDigitalJS, checkInterval);
        }});
    </script>
</body>
</html>"""
        
        # Write HTML file
        with open(output_path, 'w') as f:
            f.write(html_content)
        
        return output_path

    def _prepare_digitaljs_assets(self, output_path: str) -> Optional[str]:
        """Copy local DigitalJS assets next to the generated HTML file"""
        output_dir = Path(output_path).resolve().parent
        assets_dir = output_dir / "digitaljs_assets"
        assets_dir.mkdir(parents=True, exist_ok=True)
        has_assets = False
        
        if self.digitaljs_vendor_dir.exists():
            for filename in ("main.js", "main.js.map"):
                src = self.digitaljs_vendor_dir / filename
                if src.exists():
                    dest = assets_dir / filename
                    if not dest.exists() or src.stat().st_mtime > dest.stat().st_mtime:
                        shutil.copy(src, dest)
                    has_assets = True
        
        if has_assets:
            return assets_dir.relative_to(output_dir).as_posix()
        return None
    
    def _escape_html(self, text: str) -> str:
        """Escape HTML special characters"""
        return (text
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
                .replace("'", "&#x27;"))
