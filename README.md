# Multi-Agent State Machine to Digital Logic Circuit Converter

A Python-based multi-agent system that converts state machine images into digital logic circuits through a pipeline of specialized AI agents.

## Architecture

The system consists of four agents working in sequence:

1. **Image Extraction Agent**: Analyzes state machine diagrams and extracts structured descriptions
2. **Truth Table Generator Agent**: Generates complete truth tables from state machine descriptions
3. **K-Map Equations Agent**: Derives simplified Boolean equations using Karnaugh maps
4. **Circuit Generator Agent**: Generates Verilog code and creates DigitalJS visualizations

## Setup

### Using Docker (Recommended)

1. Create a `.env` file with your Neumotron API credentials:
```
NEUMOTRON_API_KEY=your_api_key_here
NEUMOTRON_API_URL=https://integrate.api.nvidia.com/v1/chat/completions
```

2. Build and run with Docker Compose:
```bash
docker-compose build
docker-compose run --rm state-machine-converter python main.py <path_to_state_machine_image>
```

Or build and run directly with Docker:
```bash
docker build -t state-machine-converter .
docker run --rm -v $(pwd)/input:/app/input -v $(pwd)/output:/app/output --env-file .env state-machine-converter python main.py input/<image_file>
```

### Local Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file with your Neumotron API credentials:
```
NEUMOTRON_API_KEY=your_api_key_here
NEUMOTRON_API_URL=https://integrate.api.nvidia.com/v1/chat/completions
```

3. Run the application:

**Web Interface (Recommended):**
```bash
python app.py
```
Then open your browser to `http://localhost:5000`

**Command Line:**
```bash
python main.py <path_to_state_machine_image>
```

### Model Selection

The client selects sensible defaults for you (OpenRouter uses `meta-llama/llama-3.1-8b-instruct:free` for text and `openai/gpt-4o-mini` for vision; the NVIDIA endpoint uses Nemotron). You can override these by setting the optional `NEUMOTRON_TEXT_MODEL` and `NEUMOTRON_IMAGE_MODEL` values in your `.env` file:

```
NEUMOTRON_TEXT_MODEL=meta-llama/llama-3.1-8b-instruct:free
NEUMOTRON_IMAGE_MODEL=openai/gpt-4o-mini
```

## Output

The system generates:
- Verilog code file (`circuit.v`)
- Interactive HTML visualization using DigitalJS (`circuit.html`)

## Features

- **Web Interface**: Easy-to-use web UI for uploading images and viewing results
- **Command Line**: Direct CLI for batch processing
- **Real-time Progress**: See each step of the conversion process
- **Interactive Visualization**: View circuits with DigitalJS
- **Download Results**: Get Verilog code and HTML visualizations

## Requirements

- Python 3.8+
- NVIDIA Neumotron API access (or compatible API)
- Image file (PNG, JPG, etc.) containing a state machine diagram
