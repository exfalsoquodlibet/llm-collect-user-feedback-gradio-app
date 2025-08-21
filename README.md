# LLM Gradio Feedback App

Proof of Concept - This project provides a web application for collecting and managing user feedback on Large Language Model (LLM) outputs. The app is built using Gradio and Python, and is designed to be simple to deploy and extend.

## Features
- Gradio Web interface for submitting feedback on LLM responses
- Stores feedback in JSONL format for easy analysis
- Configurable via Python files
- Easy to run locally or deploy

## TODO
- Allow for memory/chat hisory
- Export data to a postgres DB
- Better manipulate latency delay
- Host on cloud
- Refactor

## Project Structure
```
llm-gradio-feedback-app/
├── llm_feedback_app/
│   ├── __init__.py
│   ├── config.py
│   └── main.py
├── data/
│   └── feedback.jsonl
├── pyproject.toml
├── run.sh
├── README.md
└── uv.lock
```

## Getting Started

### Prerequisites
- Python 3.8+
- [Gradio](https://gradio.app/)


### Installation

0. Install `uv` if needed.

Install [uv](https://github.com/alphagov/govuk-chat-evaluation#:~:text=Install%20uv%20to%20get%20started.) to get started.

1. Clone the repository:
   ```bash
   git clone <repo-url>
   cd llm-feedback-gradio-app-prototype
   ```

2. Install dependencies using [uv](https://github.com/astral-sh/uv):
   ```bash
   uv sync
   ```

This will install all dependencies specified in `pyproject.toml`.

3. Create a `.env` file in the project root

And include the envirnment variables specified in `.env.example`.


### Running the App
You can start the app using the provided shell script:
```bash
chmod +x run.sh
./run.sh
```
Or run directly:
```bash
python llm_feedback_app/main.py
```

### Usage
- Open the Gradio web interface in your browser (URL will be shown in the terminal)
- Ask a question to the LLM (Shift+Enter)
- Submit feedback on LLM outputs
- Feedback is saved in `data/feedback.jsonl`

## Configuration
Modify `llm_feedback_app/config.py` to adjust app settings.

## Data
- All feedback is stored in `data/feedback.jsonl` in JSON Lines format.

## License
MIT License
