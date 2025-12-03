"""
Circuit Generator Agent
Generates Verilog code and DigitalJS visualization
"""
from typing import Dict, Any, Optional
from utils.neumotron_client import NeumotronClient
from utils.digitaljs_renderer import DigitalJSRenderer


class CircuitGeneratorAgent:
    """Agent that generates Verilog code from Boolean equations"""
    
    def __init__(self, client: Optional[NeumotronClient] = None):
        """
        Initialize Circuit Generator Agent
        
        Args:
            client: Neumotron client instance (creates new if None)
        """
        self.client = client or NeumotronClient()
        self.digitaljs_renderer = DigitalJSRenderer()
    
    def process(
        self, 
        equations: Dict[str, Any], 
        state_machine: Dict[str, Any],
        module_name: str = "state_machine"
    ) -> Dict[str, Any]:
        """
        Generate Verilog code and DigitalJS visualization
        
        Args:
            equations: Dictionary containing Boolean equations
            state_machine: Original state machine description
            module_name: Name for the Verilog module
            
        Returns:
            Dictionary containing both full and cleaned Verilog code and DigitalJS data
        """
        # Generate Verilog code (full version with explanations)
        verilog_code_full = self._generate_verilog(equations, state_machine, module_name)
        
        # Extract pure Verilog code for DigitalJS (no markdown, no explanations)
        verilog_code_clean = self._extract_pure_verilog(verilog_code_full)
        
        # Generate DigitalJS representation using clean code
        digitaljs_data = self.digitaljs_renderer.convert_to_digitaljs(
            verilog_code_clean, 
            equations, 
            state_machine
        )
        
        return {
            "verilog_code": verilog_code_full,  # Full version for display
            "verilog_code_clean": verilog_code_clean,  # Clean version for DigitalJS
            "digitaljs_data": digitaljs_data,
            "module_name": module_name
        }
    
    def _generate_verilog(
        self, 
        equations: Dict[str, Any], 
        state_machine: Dict[str, Any],
        module_name: str
    ) -> str:
        """Generate Verilog code from Boolean equations (returns full response with explanations)"""
        # Create prompt for Verilog generation
        prompt = self._create_verilog_prompt(equations, state_machine, module_name)
        
        # Get Verilog code from Neumotron
        verilog_code = self.client.generate_code(prompt, language="verilog")
        
        # Return the full response (with explanations)
        return verilog_code
    
    def _create_verilog_prompt(
        self, 
        equations: Dict[str, Any], 
        state_machine: Dict[str, Any],
        module_name: str
    ) -> str:
        """Create prompt for Verilog code generation"""
        # Extract variable names
        variables = equations.get("variables", {})
        state_bits = variables.get("state_bits", ["Q0", "Q1"])
        inputs = variables.get("inputs", [])
        
        # Get equations
        next_state_eqs = equations.get("next_state_equations", {})
        output_eqs = equations.get("output_equations", {})
        
        prompt = f"""Generate a complete Verilog module for a state machine with the following specifications:

Module name: {module_name}

State bits: {', '.join(state_bits)}
Inputs: {', '.join(inputs) if inputs else 'None'}
Outputs: {', '.join(output_eqs.keys()) if output_eqs else 'None'}

Next state equations:
{self._format_equations_for_prompt(next_state_eqs)}

Output equations:
{self._format_equations_for_prompt(output_eqs)}

Requirements:
1. Use standard Verilog syntax (Verilog-2001 or SystemVerilog)
2. Include proper module declaration with all ports
3. Use continuous assignments (assign statements) for combinational logic
4. Include clock and reset if needed for sequential logic
5. Add comments explaining the circuit
6. Use meaningful signal names
7. Handle all state bits and outputs
8. Include proper wire declarations

Generate complete, synthesizable Verilog code."""
        
        return prompt
    
    def _format_equations_for_prompt(self, equations: Dict[str, str]) -> str:
        """Format equations for prompt"""
        lines = []
        for key, eq in equations.items():
            lines.append(f"  {key}: {eq}")
        return "\n".join(lines) if lines else "  None"
    
    def _extract_pure_verilog(self, code: str) -> str:
        """
        Extract pure Verilog code from response (remove markdown and explanations)
        
        This extracts only the Verilog module code between 'module' and 'endmodule'
        keywords, removing all markdown formatting and explanatory text.
        """
        import re
        
        code = code.strip()
        
        # First, try to extract from markdown code blocks
        verilog_block_pattern = r'```(?:verilog)?\s*(.*?)```'
        matches = re.findall(verilog_block_pattern, code, re.DOTALL)
        if matches:
            # Use the first code block
            code = matches[0].strip()
        
        # Now extract the actual module code
        # Find the module declaration and endmodule
        module_pattern = r'(module\s+\w+.*?endmodule)'
        module_match = re.search(module_pattern, code, re.DOTALL)
        
        if module_match:
            verilog_code = module_match.group(1)
        else:
            # If no module found, remove markdown anyway
            code = code.replace("```verilog", "").replace("```", "")
            verilog_code = code.strip()
        
        return verilog_code.strip()

