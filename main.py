#!/usr/bin/env python3
"""
Main Orchestrator
Coordinates the multi-agent pipeline for state machine to circuit conversion
"""
import sys
import os
import json
import argparse
from pathlib import Path

from agents.image_extractor import ImageExtractorAgent
from agents.truth_table_generator import TruthTableGeneratorAgent
from agents.kmap_equations import KMapEquationsAgent
from agents.circuit_generator import CircuitGeneratorAgent
from utils.digitaljs_renderer import DigitalJSRenderer


def main():
    """Main orchestration function"""
    parser = argparse.ArgumentParser(
        description="Convert state machine images to digital logic circuits"
    )
    parser.add_argument(
        "image_path",
        type=str,
        help="Path to state machine image file"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="output",
        help="Output directory for generated files (default: output)"
    )
    parser.add_argument(
        "--module-name",
        type=str,
        default="state_machine",
        help="Name for the Verilog module (default: state_machine)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    
    args = parser.parse_args()
    
    # Validate input image
    image_path = Path(args.image_path)
    if not image_path.exists():
        print(f"Error: Image file not found: {image_path}")
        sys.exit(1)
    
    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("Multi-Agent State Machine to Circuit Converter")
    print("=" * 60)
    print(f"Input image: {image_path}")
    print(f"Output directory: {output_dir}")
    print()
    
    try:
        # Initialize agents
        print("[1/4] Initializing Image Extractor Agent...")
        image_agent = ImageExtractorAgent()
        
        print("[2/4] Initializing Truth Table Generator Agent...")
        truth_table_agent = TruthTableGeneratorAgent()
        
        print("[3/4] Initializing K-Map Equations Agent...")
        kmap_agent = KMapEquationsAgent()
        
        print("[4/4] Initializing Circuit Generator Agent...")
        circuit_agent = CircuitGeneratorAgent()
        
        print()
        print("=" * 60)
        print("Processing Pipeline")
        print("=" * 60)
        
        # Step 1: Extract state machine from image
        print("\n[Step 1] Extracting state machine from image...")
        state_machine = image_agent.process(str(image_path))
        if args.verbose:
            print(f"Extracted state machine: {json.dumps(state_machine, indent=2)}")
        print(f"✓ Found {len(state_machine.get('states', []))} states")
        print(f"✓ Found {len(state_machine.get('transitions', []))} transitions")
        
        # Save intermediate result
        state_machine_file = output_dir / "state_machine.json"
        with open(state_machine_file, 'w') as f:
            json.dump(state_machine, f, indent=2)
        print(f"  → Saved to: {state_machine_file}")
        
        # Step 2: Generate truth table
        print("\n[Step 2] Generating truth table...")
        truth_table = truth_table_agent.process(state_machine)
        if args.verbose:
            print(f"Truth table rows: {len(truth_table.get('rows', []))}")
        print(f"✓ Generated truth table with {len(truth_table.get('rows', []))} rows")
        
        # Save intermediate result
        truth_table_file = output_dir / "truth_table.json"
        with open(truth_table_file, 'w') as f:
            json.dump(truth_table, f, indent=2)
        print(f"  → Saved to: {truth_table_file}")
        
        # Step 3: Generate K-map equations
        print("\n[Step 3] Deriving Boolean equations using K-maps...")
        equations = kmap_agent.process(truth_table)
        if args.verbose:
            print(f"Equations: {json.dumps(equations, indent=2)}")
        print(f"✓ Generated {len(equations.get('next_state_equations', {}))} next-state equations")
        print(f"✓ Generated {len(equations.get('output_equations', {}))} output equations")
        
        # Save intermediate result
        equations_file = output_dir / "equations.json"
        with open(equations_file, 'w') as f:
            json.dump(equations, f, indent=2)
        print(f"  → Saved to: {equations_file}")
        
        # Step 4: Generate Verilog and DigitalJS visualization
        print("\n[Step 4] Generating Verilog code and circuit visualization...")
        circuit_result = circuit_agent.process(
            equations, 
            state_machine, 
            args.module_name
        )
        
        verilog_code_full = circuit_result["verilog_code"]
        verilog_code_clean = circuit_result["verilog_code_clean"]
        digitaljs_data = circuit_result["digitaljs_data"]
        
        # Save full Verilog code (with explanations for user)
        verilog_file = output_dir / "circuit.v"
        with open(verilog_file, 'w') as f:
            f.write(verilog_code_full)
        print(f"✓ Generated Verilog code (with documentation)")
        print(f"  → Saved to: {verilog_file}")
        
        # Save clean Verilog code (for DigitalJS)
        verilog_digitaljs_file = output_dir / "circuit_digitaljs.v"
        with open(verilog_digitaljs_file, 'w') as f:
            f.write(verilog_code_clean)
        print(f"✓ Generated clean Verilog code (for DigitalJS)")
        print(f"  → Saved to: {verilog_digitaljs_file}")
        
        # Generate HTML with DigitalJS visualization
        html_file = output_dir / "circuit.html"
        renderer = DigitalJSRenderer()
        renderer.generate_html(digitaljs_data, verilog_code_full, verilog_code_clean, str(html_file))
        print(f"✓ Generated DigitalJS visualization")
        print(f"  → Saved to: {html_file}")
        
        print()
        print("=" * 60)
        print("Processing Complete!")
        print("=" * 60)
        print(f"\nOutput files:")
        print(f"  - Verilog code (with docs): {verilog_file}")
        print(f"  - Verilog code (for DigitalJS): {verilog_digitaljs_file}")
        print(f"  - Circuit visualization: {html_file}")
        print(f"  - State machine: {state_machine_file}")
        print(f"  - Truth table: {truth_table_file}")
        print(f"  - Equations: {equations_file}")
        print(f"\nOpen {html_file} in a web browser to view the circuit visualization.")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

