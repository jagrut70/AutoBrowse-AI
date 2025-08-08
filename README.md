# AutoBrowse AI

An intelligent browser automation system powered by AI that can perform complex web tasks using natural language commands and voice input.

## 🚀 Features

- **Voice-Controlled Browser Automation**: Speak your requests and let AI handle the browser interactions
- **Flight Search Automation**: Intelligent flight search with filtering and comparison
- **Natural Language Processing**: Convert spoken commands into precise browser actions
- **Multi-Website Support**: Works with major travel booking platforms
- **Real-time Transcription**: Live voice-to-text using OpenAI Whisper API

## 🛠️ Technology Stack

- **Python 3.10+**
- **OpenAI GPT-4o** - Natural language processing and task generation
- **OpenAI Whisper** - Voice-to-text transcription
- **Browser-use** - Browser automation framework
- **Playwright** - Web browser control
- **LangChain** - AI agent orchestration

## 📋 Prerequisites

- Python 3.10 or higher
- OpenAI API key
- Microphone access (for voice features)

## 🚀 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/autobrowse-ai.git
   cd autobrowse-ai
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

## 🔧 Configuration

Create a `.env` file in the root directory:

```env
OPENAI_API_KEY=your_openai_api_key_here
LOG_LEVEL=INFO
HEADLESS_MODE=false
```

## 📖 Usage

### Voice-Controlled Flight Search

```bash
python src/voice_controller.py
```

Speak your flight request, for example:
- "Find flights from New York to London next weekend"
- "Search for cheap flights to Tokyo under $500"

### Programmatic Flight Search

```bash
python src/flight_search.py
```

### Test OpenAI Connection

```bash
python tests/test_openai.py
```

## 🏗️ Project Structure

```
autobrowse-ai/
├── src/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── browser_agent.py
│   │   ├── voice_processor.py
│   │   └── flight_parser.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── logger.py
│   │   └── config.py
│   ├── voice_controller.py
│   └── flight_search.py
├── tests/
│   ├── __init__.py
│   ├── test_openai.py
│   └── test_browser_agent.py
├── data/
│   └── top_7_gainers.csv
├── logs/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 🔍 Core Components

### Browser Agent (`src/core/browser_agent.py`)
- Manages browser automation tasks
- Handles website interactions
- Processes AI-generated instructions

### Voice Processor (`src/core/voice_processor.py`)
- Records and transcribes audio
- Normalizes natural language input
- Converts speech to actionable tasks

### Flight Parser (`src/core/flight_parser.py`)
- Extracts flight information from web pages
- Handles date normalization
- Processes pricing and availability data

## 🧪 Testing

Run the test suite:

```bash
python -m pytest tests/
```

## 📝 Logging

The application uses structured logging with different levels:
- `DEBUG`: Detailed debugging information
- `INFO`: General operational messages
- `WARNING`: Warning messages
- `ERROR`: Error messages

Logs are stored in the `logs/` directory.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This tool is for educational and personal use only. Please respect website terms of service and rate limits when using this automation tool.

## 🆘 Support

If you encounter any issues or have questions, please:
1. Check the [Issues](https://github.com/yourusername/autobrowse-ai/issues) page
2. Create a new issue with detailed information
3. Include logs and error messages

## 🔮 Roadmap

- [ ] Support for more travel websites
- [ ] Hotel booking automation
- [ ] Car rental search
- [ ] Multi-language support
- [ ] Mobile app version
- [ ] API endpoints for integration
