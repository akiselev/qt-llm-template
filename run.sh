#!/bin/bash
# Quick launcher script for the Qt LLM Template application

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Run the application
python3 app.py
