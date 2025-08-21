#!/bin/bash

# Run script for the LLM feedback app

echo "🚀 Starting LLM Feedback App..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo ".env file not found!"
    echo "Please create a .env file with your OPENAI_API_KEY, and gradio app's USERNAME and PASSWORD"
    exit 1
fi

# Run the application
echo "📡 Launching Gradio app..."
uv run python -m llm_feedback_app.main
# uv run gradio main.py
