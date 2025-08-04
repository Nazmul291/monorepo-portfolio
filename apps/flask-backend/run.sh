#!/bin/bash

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Install requirements if needed
pip install -q -r requirements.txt 2>/dev/null

# Run the Flask application
echo "Starting Flask Analytics Server..."
echo "Server will be available at http://localhost:5000"
echo "API Documentation: see postman/README.md"
echo "Press CTRL+C to stop"
echo ""
python src/app.py