"""
K-Map Equations Agent
Derives circuit equations using Karnaugh maps
"""
import json
from typing import Dict, Any, List, Optional
from utils.neumotron_client import NeumotronClient


class KMapEquationsAgent:
    """Agent that generates Boolean equations from truth tables using K-maps"""
    
    def __init__(self, client: Optional[NeumotronClient] = None):
        """
        Initialize K-Map Equations Agent
        
        Args:
            client: Neumotron client instance (creates new if None)
        """
        self.client = client or NeumotronClient()
    
    def process(self, truth_table: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate Boolean equations from truth table using K-maps
        
        Args:
            truth_table: Dictionary containing truth table data
            
        Returns:
            Dictionary containing Boolean equations for each output
        """
        # Create prompt for K-map equation generation
        prompt = self._create_kmap_prompt(truth_table)
        
        # Get response from Neumotron
        response_text = self.client.extract_structured_data(prompt)
        
        # Parse equations
        equations = self._parse_response(response_text)
        
        # Validate and format equations
        formatted_equations = self._format_equations(equations, truth_table)
        
        return formatted_equations
    
    def _create_kmap_prompt(self, truth_table: Dict[str, Any]) -> str:
        """Create prompt for K-map equation generation"""
        truth_table_json = json.dumps(truth_table, indent=2)
        
        prompt = f"""Given this truth table:

{truth_table_json}

Use Karnaugh map (K-map) minimization techniques to derive simplified Boolean equations for each output bit.

For each output (next_state bits and other outputs), provide the minimized Boolean equation in sum-of-products (SOP) form.

Return the result in JSON format:

{{
  "next_state_equations": {{
    "bit_0": "equation_string",
    "bit_1": "equation_string",
    ...
  }},
  "output_equations": {{
    "output1": "equation_string",
    "output2": "equation_string",
    ...
  }},
  "variables": {{
    "state_bits": ["Q0", "Q1", ...],
    "inputs": ["I0", "I1", ...]
  }},
  "simplification_method": "kmap",
  "minterms": {{
    "next_state_bit_0": [0, 1, 3, ...],
    "output1": [2, 5, 7, ...]
  }}
}}

Use standard notation:
- AND: AB or A·B or A&B
- OR: A+B or A|B
- NOT: A' or ~A or !A
- Use parentheses for grouping: (A+B)(C+D)

Ensure all equations are minimized using K-map techniques."""
        
        return prompt
    
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse JSON from Neumotron response"""
        response_text = response_text.strip()
        
        # Remove markdown code blocks if present
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        elif response_text.startswith("```"):
            response_text = response_text[3:]
        
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        
        response_text = response_text.strip()
        
        try:
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            # Try to find JSON object in text
            start_idx = response_text.find("{")
            
            if start_idx >= 0:
                # Count braces to find the end of the JSON object
                brace_count = 0
                end_idx = start_idx
                in_string = False
                escape_next = False
                
                for i in range(start_idx, len(response_text)):
                    char = response_text[i]
                    
                    if escape_next:
                        escape_next = False
                        continue
                    
                    if char == '\\':
                        escape_next = True
                        continue
                    
                    if char == '"':
                        in_string = not in_string
                        continue
                    
                    if not in_string:
                        if char == '{':
                            brace_count += 1
                        elif char == '}':
                            brace_count -= 1
                            if brace_count == 0:
                                end_idx = i + 1
                                break
                
                if end_idx > start_idx:
                    json_str = response_text[start_idx:end_idx]
                    try:
                        return json.loads(json_str)
                    except json.JSONDecodeError:
                        pass
            
            raise ValueError(f"Could not parse JSON from response. Error: {str(e)}")
    
    def _format_equations(
        self, 
        equations: Dict[str, Any], 
        truth_table: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Format and validate equations"""
        formatted = {
            "next_state_equations": {},
            "output_equations": {},
            "variables": equations.get("variables", {}),
            "simplification_method": equations.get("simplification_method", "kmap"),
            "minterms": equations.get("minterms", {})
        }
        
        # Format next state equations
        next_state_eqs = equations.get("next_state_equations", {})
        num_state_bits = truth_table.get("num_state_bits", 0)
        
        for i in range(num_state_bits):
            bit_key = f"bit_{i}"
            if bit_key in next_state_eqs:
                formatted["next_state_equations"][bit_key] = next_state_eqs[bit_key]
            else:
                # Default equation if not provided
                formatted["next_state_equations"][bit_key] = "0"
        
        # Format output equations
        output_eqs = equations.get("output_equations", {})
        formatted["output_equations"] = output_eqs
        
        # Ensure all equations are strings
        for key, value in formatted["next_state_equations"].items():
            if not isinstance(value, str):
                formatted["next_state_equations"][key] = str(value)
        
        for key, value in formatted["output_equations"].items():
            if not isinstance(value, str):
                formatted["output_equations"][key] = str(value)
        
        return formatted

