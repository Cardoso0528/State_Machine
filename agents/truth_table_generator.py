"""
Truth Table Generator Agent
Generates truth table from state machine description
"""
import json
from typing import Dict, Any, List, Optional
from utils.neumotron_client import NeumotronClient


class TruthTableGeneratorAgent:
    """Agent that generates truth tables from state machine descriptions"""
    
    def __init__(self, client: Optional[NeumotronClient] = None):
        """
        Initialize Truth Table Generator Agent
        
        Args:
            client: Neumotron client instance (creates new if None)
        """
        self.client = client or NeumotronClient()
    
    def process(self, state_machine: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate truth table from state machine description
        
        Args:
            state_machine: Dictionary containing state machine description
            
        Returns:
            Dictionary containing truth table data
        """
        # Create prompt for truth table generation
        prompt = self._create_truth_table_prompt(state_machine)
        
        # Get response from Neumotron
        response_text = self.client.extract_structured_data(prompt)
        
        # Parse and validate truth table
        truth_table = self._parse_response(response_text)
        
        # Generate complete truth table with all combinations
        complete_truth_table = self._generate_complete_truth_table(
            state_machine, 
            truth_table
        )
        
        return complete_truth_table
    
    def _create_truth_table_prompt(self, state_machine: Dict[str, Any]) -> str:
        """Create prompt for truth table generation"""
        state_machine_json = json.dumps(state_machine, indent=2)
        
        prompt = f"""Given this state machine description:

{state_machine_json}

Generate a complete truth table in JSON format with the following structure:

{{
  "inputs": ["present_state_bits", "input1", "input2", ...],
  "outputs": ["next_state_bits", "output1", "output2", ...],
  "rows": [
    {{
      "present_state": "state_name",
      "present_state_binary": "binary_value",
      "input_values": {{"input1": 0, "input2": 1, ...}},
      "next_state": "state_name",
      "next_state_binary": "binary_value",
      "output_values": {{"output1": 0, "output2": 1, ...}},
      "row_number": 0
    }}
  ]
}}

Include ALL possible combinations of present state and inputs. For each row, specify:
- Present state (name and binary encoding)
- All input values
- Next state (name and binary encoding)
- All output values

Make sure to cover every state transition defined in the state machine."""
        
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
    
    def _generate_complete_truth_table(
        self, 
        state_machine: Dict[str, Any], 
        partial_truth_table: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate complete truth table with all input combinations"""
        # Extract information
        states = {s["name"]: s["binary_encoding"] for s in state_machine["states"]}
        inputs = [inp["name"] for inp in state_machine.get("inputs", [])]
        outputs = [out["name"] for out in state_machine.get("outputs", [])]
        
        # Determine number of state bits needed
        num_states = len(states)
        num_state_bits = len(list(states.values())[0]) if states else 0
        
        # Determine number of input bits
        num_inputs = len(inputs)
        num_input_combinations = 2 ** num_inputs if num_inputs > 0 else 1
        
        # Build complete truth table
        rows = []
        row_num = 0
        
        for state_name, state_binary in states.items():
            if num_inputs == 0:
                # No inputs, just one row per state
                row = self._create_truth_table_row(
                    state_machine, 
                    state_name, 
                    state_binary, 
                    {}, 
                    row_num
                )
                if row:
                    rows.append(row)
                    row_num += 1
            else:
                # Generate all input combinations
                for input_combo in range(num_input_combinations):
                    input_values = {}
                    for i, inp_name in enumerate(inputs):
                        input_values[inp_name] = (input_combo >> i) & 1
                    
                    row = self._create_truth_table_row(
                        state_machine,
                        state_name,
                        state_binary,
                        input_values,
                        row_num
                    )
                    if row:
                        rows.append(row)
                        row_num += 1
        
        return {
            "inputs": ["present_state"] + inputs,
            "outputs": ["next_state"] + outputs,
            "rows": rows,
            "num_state_bits": num_state_bits,
            "num_input_bits": num_inputs,
            "num_output_bits": len(outputs)
        }
    
    def _create_truth_table_row(
        self,
        state_machine: Dict[str, Any],
        present_state: str,
        present_state_binary: str,
        input_values: Dict[str, int],
        row_num: int
    ) -> Optional[Dict[str, Any]]:
        """Create a single truth table row"""
        # Find matching transition
        transitions = state_machine.get("transitions", [])
        
        next_state = present_state  # Default: stay in same state
        next_state_binary = present_state_binary
        output_values = {}
        
        # Initialize outputs to 0
        for output in state_machine.get("outputs", []):
            output_values[output["name"]] = 0
        
        # Find transition that matches
        for transition in transitions:
            if transition.get("from_state") == present_state:
                # Check if input condition matches
                condition = transition.get("condition", "")
                if self._evaluate_condition(condition, input_values):
                    next_state = transition.get("to_state", present_state)
                    # Find binary encoding for next state
                    for state in state_machine["states"]:
                        if state["name"] == next_state:
                            next_state_binary = state["binary_encoding"]
                            break
                    
                    # Set outputs
                    output_str = transition.get("output", "")
                    output_values = self._parse_outputs(output_str, state_machine.get("outputs", []))
                    break
        
        return {
            "present_state": present_state,
            "present_state_binary": present_state_binary,
            "input_values": input_values,
            "next_state": next_state,
            "next_state_binary": next_state_binary,
            "output_values": output_values,
            "row_number": row_num
        }
    
    def _evaluate_condition(self, condition: str, input_values: Dict[str, int]) -> bool:
        """Evaluate input condition (simplified - can be enhanced)"""
        if not condition or condition.lower() in ["1", "true", "always"]:
            return True
        if condition.lower() in ["0", "false", "never"]:
            return False
        
        # Simple evaluation - check if condition matches input values
        # This is a simplified version; could be enhanced with proper expression parsing
        for inp_name, inp_value in input_values.items():
            if inp_name in condition:
                # Check if condition requires this input to be 1 or 0
                if f"{inp_name}'" in condition or f"~{inp_name}" in condition or f"!{inp_name}" in condition:
                    if inp_value == 1:
                        return False
                elif inp_name in condition and inp_value == 0:
                    # If input is mentioned but not negated, it should be 1
                    if "|" not in condition and "&" not in condition:
                        return False
        
        return True
    
    def _parse_outputs(self, output_str: str, outputs: List[Dict[str, Any]]) -> Dict[str, int]:
        """Parse output string into output values dictionary"""
        output_values = {}
        
        for output in outputs:
            output_name = output["name"]
            # Default to 0
            output_values[output_name] = 0
            
            # Simple parsing - check if output name appears in output string
            if output_name in output_str:
                # Try to extract value
                if "1" in output_str or "high" in output_str.lower():
                    output_values[output_name] = 1
        
        return output_values

