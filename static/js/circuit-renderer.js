// Simple Circuit Renderer for Verilog Code
class CircuitRenderer {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.gates = [];
        this.wires = [];
        this.inputs = [];
        this.outputs = [];
    }

    parseVerilog(verilogCode) {
        // Extract inputs
        const inputMatches = verilogCode.match(/input\s+(?:\[.*?\]\s+)?(\w+(?:\s*,\s*\w+)*)/g);
        if (inputMatches) {
            inputMatches.forEach(match => {
                const names = match.replace(/input\s+(?:\[.*?\]\s+)?/, '').split(',');
                names.forEach(name => {
                    this.inputs.push(name.trim());
                });
            });
        }

        // Extract outputs
        const outputMatches = verilogCode.match(/output\s+(?:\[.*?\]\s+)?(\w+(?:\s*,\s*\w+)*)/g);
        if (outputMatches) {
            outputMatches.forEach(match => {
                const names = match.replace(/output\s+(?:\[.*?\]\s+)?/, '').split(',');
                names.forEach(name => {
                    this.outputs.push(name.trim());
                });
            });
        }

        // Extract assign statements to determine gates
        const assignMatches = verilogCode.matchAll(/assign\s+(\w+)\s*=\s*([^;]+);/g);
        for (const match of assignMatches) {
            const output = match[1];
            const expression = match[2];
            this.parseExpression(output, expression);
        }
    }

    parseExpression(output, expression) {
        // Detect gate types based on operators
        if (expression.includes('&') && expression.includes('|')) {
            this.gates.push({ type: 'COMPLEX', output, expression });
        } else if (expression.includes('&')) {
            this.gates.push({ type: 'AND', output, expression });
        } else if (expression.includes('|')) {
            this.gates.push({ type: 'OR', output, expression });
        } else if (expression.includes('~') || expression.includes('!')) {
            this.gates.push({ type: 'NOT', output, expression });
        } else if (expression.includes('^')) {
            this.gates.push({ type: 'XOR', output, expression });
        } else {
            this.gates.push({ type: 'WIRE', output, expression });
        }
    }

    render() {
        const width = 1000;
        const height = Math.max(400, (this.inputs.length + this.outputs.length + this.gates.length) * 80);
        
        let svg = `
            <svg width="${width}" height="${height}" xmlns="http://www.w3.org/2000/svg">
                <defs>
                    <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
                        <polygon points="0 0, 10 3.5, 0 7" fill="#333" />
                    </marker>
                </defs>
        `;

        // Draw inputs on the left
        let yPos = 50;
        this.inputs.forEach((input, idx) => {
            svg += this.drawInput(50, yPos, input);
            yPos += 60;
        });

        // Draw gates in the middle
        yPos = 50;
        this.gates.forEach((gate, idx) => {
            svg += this.drawGate(400, yPos, gate);
            yPos += 80;
        });

        // Draw outputs on the right
        yPos = 50;
        this.outputs.forEach((output, idx) => {
            svg += this.drawOutput(750, yPos, output);
            yPos += 60;
        });

        // Draw some basic connections
        svg += this.drawConnections();

        svg += '</svg>';
        
        this.container.innerHTML = `
            <div style="background: white; padding: 20px; border-radius: 8px; overflow-x: auto;">
                ${svg}
            </div>
            <div style="margin-top: 20px; padding: 15px; background: #f8f9fa; border-radius: 6px;">
                <h4>Circuit Summary</h4>
                <p><strong>Inputs:</strong> ${this.inputs.join(', ')}</p>
                <p><strong>Outputs:</strong> ${this.outputs.join(', ')}</p>
                <p><strong>Gates:</strong> ${this.gates.length} logic gates</p>
            </div>
        `;
    }

    drawInput(x, y, label) {
        return `
            <g>
                <circle cx="${x}" cy="${y}" r="15" fill="#4CAF50" stroke="#333" stroke-width="2"/>
                <text x="${x}" y="${y + 5}" text-anchor="middle" fill="white" font-size="12" font-weight="bold">IN</text>
                <text x="${x - 60}" y="${y + 5}" text-anchor="start" fill="#333" font-size="14">${label}</text>
                <line x1="${x + 15}" y1="${y}" x2="${x + 50}" y2="${y}" stroke="#333" stroke-width="2" marker-end="url(#arrowhead)"/>
            </g>
        `;
    }

    drawOutput(x, y, label) {
        return `
            <g>
                <circle cx="${x}" cy="${y}" r="15" fill="#FF5722" stroke="#333" stroke-width="2"/>
                <text x="${x}" y="${y + 5}" text-anchor="middle" fill="white" font-size="11" font-weight="bold">OUT</text>
                <text x="${x + 30}" y="${y + 5}" text-anchor="start" fill="#333" font-size="14">${label}</text>
                <line x1="${x - 50}" y1="${y}" x2="${x - 15}" y2="${y}" stroke="#333" stroke-width="2" marker-end="url(#arrowhead)"/>
            </g>
        `;
    }

    drawGate(x, y, gate) {
        let gateShape = '';
        const gateWidth = 80;
        const gateHeight = 50;

        switch (gate.type) {
            case 'AND':
                gateShape = `
                    <path d="M ${x} ${y - gateHeight/2} L ${x + gateWidth/2} ${y - gateHeight/2} 
                             Q ${x + gateWidth} ${y - gateHeight/2} ${x + gateWidth} ${y} 
                             Q ${x + gateWidth} ${y + gateHeight/2} ${x + gateWidth/2} ${y + gateHeight/2} 
                             L ${x} ${y + gateHeight/2} Z" 
                          fill="#2196F3" stroke="#333" stroke-width="2"/>
                    <text x="${x + gateWidth/2}" y="${y + 5}" text-anchor="middle" fill="white" font-size="14" font-weight="bold">AND</text>
                `;
                break;
            case 'OR':
                gateShape = `
                    <path d="M ${x} ${y - gateHeight/2} Q ${x + 20} ${y} ${x} ${y + gateHeight/2} 
                             L ${x + gateWidth/2} ${y + gateHeight/2} 
                             Q ${x + gateWidth} ${y} ${x + gateWidth/2} ${y - gateHeight/2} Z" 
                          fill="#9C27B0" stroke="#333" stroke-width="2"/>
                    <text x="${x + gateWidth/2}" y="${y + 5}" text-anchor="middle" fill="white" font-size="14" font-weight="bold">OR</text>
                `;
                break;
            case 'NOT':
                gateShape = `
                    <polygon points="${x},${y - gateHeight/2} ${x + gateWidth},${y} ${x},${y + gateHeight/2}" 
                             fill="#FF9800" stroke="#333" stroke-width="2"/>
                    <circle cx="${x + gateWidth + 8}" cy="${y}" r="8" fill="white" stroke="#333" stroke-width="2"/>
                    <text x="${x + gateWidth/2}" y="${y + 5}" text-anchor="middle" fill="white" font-size="14" font-weight="bold">NOT</text>
                `;
                break;
            case 'XOR':
                gateShape = `
                    <path d="M ${x} ${y - gateHeight/2} Q ${x + 20} ${y} ${x} ${y + gateHeight/2} 
                             L ${x + gateWidth/2} ${y + gateHeight/2} 
                             Q ${x + gateWidth} ${y} ${x + gateWidth/2} ${y - gateHeight/2} Z" 
                          fill="#00BCD4" stroke="#333" stroke-width="2"/>
                    <path d="M ${x - 10} ${y - gateHeight/2} Q ${x + 10} ${y} ${x - 10} ${y + gateHeight/2}" 
                          fill="none" stroke="#333" stroke-width="2"/>
                    <text x="${x + gateWidth/2}" y="${y + 5}" text-anchor="middle" fill="white" font-size="14" font-weight="bold">XOR</text>
                `;
                break;
            default:
                gateShape = `
                    <rect x="${x}" y="${y - gateHeight/2}" width="${gateWidth}" height="${gateHeight}" 
                          fill="#607D8B" stroke="#333" stroke-width="2" rx="5"/>
                    <text x="${x + gateWidth/2}" y="${y + 5}" text-anchor="middle" fill="white" font-size="12" font-weight="bold">LOGIC</text>
                `;
        }

        return `
            <g>
                ${gateShape}
                <text x="${x + gateWidth/2}" y="${y + gateHeight/2 + 20}" text-anchor="middle" fill="#666" font-size="11">${gate.output}</text>
                <line x1="${x - 50}" y1="${y}" x2="${x}" y2="${y}" stroke="#333" stroke-width="2"/>
                <line x1="${x + gateWidth}" y1="${y}" x2="${x + gateWidth + 50}" y2="${y}" stroke="#333" stroke-width="2" marker-end="url(#arrowhead)"/>
            </g>
        `;
    }

    drawConnections() {
        // Simple connection lines between components
        return '';
    }
}

