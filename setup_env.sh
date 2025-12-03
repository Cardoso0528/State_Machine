#!/bin/bash
# Helper script to set up environment variables

echo "Setting up Neumotron API configuration..."

# Check if .env exists
if [ -f .env ]; then
    echo ".env file already exists. Updating NEUMOTRON_IMAGE_API_KEY..."
    # Update or add NEUMOTRON_IMAGE_API_KEY
    if grep -q "NEUMOTRON_IMAGE_API_KEY" .env; then
        sed -i '' 's/NEUMOTRON_IMAGE_API_KEY=.*/NEUMOTRON_IMAGE_API_KEY=your_image_api_key_here/' .env
    else
        echo "NEUMOTRON_IMAGE_API_KEY=your_image_api_key_here" >> .env
    fi
else
    echo "Creating .env file..."
    cat > .env << EOF
NEUMOTRON_API_KEY=your_api_key_here
NEUMOTRON_API_URL=https://api.nvidia.com/v1/chat/completions
NEUMOTRON_IMAGE_API_KEY=your_image_api_key_here
EOF
    echo "Created .env file. Please update NEUMOTRON_API_KEY with your main API key."
fi

echo "Done! NEUMOTRON_IMAGE_API_KEY has been configured."

