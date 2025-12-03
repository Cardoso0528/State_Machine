"""
Image Extraction Agent
Extracts and explains state machine from input image
"""
import json
import os
from typing import Dict, Any, Optional
from PIL import Image
from utils.neumotron_client import NeumotronClient


class ImageExtractorAgent:
    """Agent that extracts state machine information from images"""
    
    def __init__(self, client: Optional[NeumotronClient] = None):
        """
        Initialize Image Extractor Agent
        
        Args:
            client: Neumotron client instance (creates new if None)
        """
        self.client = client or NeumotronClient()
    
    def process(self, image_path: str) -> Dict[str, Any]:
        """
        Process image and extract state machine description
        
        Args:
            image_path: Path to state machine image file
            
        Returns:
            Dictionary containing structured state machine description
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image file not found: {image_path}")
        
        # Verify it's a valid image
        try:
            Image.open(image_path).verify()
        except Exception as e:
            raise ValueError(f"Invalid image file: {str(e)}")
        
        # Create prompt for state machine extraction
        prompt = """Analyze this state machine diagram and extract the following information in JSON format:

{
  "type": "mealy" or "moore",
  "states": [
    {
      "name": "state_name",
      "binary_encoding": "binary_value",
      "description": "state description"
    }
  ],
  "inputs": [
    {
      "name": "input_name",
      "description": "input description"
    }
  ],
  "outputs": [
    {
      "name": "output_name",
      "description": "output description"
    }
  ],
  "transitions": [
    {
      "from_state": "source_state",
      "to_state": "destination_state",
      "condition": "input_condition",
      "output": "output_value"
    }
  ],
  "initial_state": "state_name",
  "description": "overall state machine description"
}

Be thorough and extract all states, transitions, inputs, and outputs. Include binary encodings for each state."""
        
        # Get response from Neumotron
        response_text = self.client.extract_structured_data(prompt, image_path=image_path)
        
        # Try to parse JSON from response
        state_machine = self._parse_response(response_text)
        
        # Validate extracted data
        self._validate_state_machine(state_machine)
        
        return state_machine
    
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse JSON from Neumotron response"""
        # Try to extract JSON from response (might have markdown code blocks)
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
            # If direct parsing fails, try to find JSON object in text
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
    
    def _validate_state_machine(self, state_machine: Dict[str, Any]) -> None:
        """Validate extracted state machine data"""
        required_fields = ["states", "transitions", "inputs"]
        
        for field in required_fields:
            if field not in state_machine:
                raise ValueError(f"Missing required field: {field}")
        
        if not isinstance(state_machine["states"], list) or len(state_machine["states"]) == 0:
            raise ValueError("State machine must have at least one state")
        
        if not isinstance(state_machine["transitions"], list):
            raise ValueError("Transitions must be a list")
        
        # Validate state encodings
        for state in state_machine["states"]:
            if "name" not in state:
                raise ValueError("Each state must have a name")
            if "binary_encoding" not in state:
                raise ValueError(f"State {state.get('name', 'unknown')} must have binary_encoding")

