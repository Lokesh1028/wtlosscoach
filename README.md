# AI Weight Loss Coach

A Streamlit-based AI-powered weight loss coaching application that analyzes InBody reports and provides personalized recommendations.

## Features

- 📊 **InBody Report Analysis**: Upload and extract health metrics using GPT-4o vision
- 🤖 **AI Coach**: Get personalized recommendations for activities and diet
- 📱 **Daily Tracker**: Track your daily activities and progress
- 💬 **Chatbot**: Interactive AI coach for ongoing support
- 🎯 **Goal Management**: Break down weight loss goals into achievable cycles
- 🇮🇳 **Indian Cuisine Focus**: Diet plans tailored to Indian food preferences

## Setup

### Prerequisites
- Python 3.8+
- OpenAI API key

### Installation

1. **Clone or download the project**
   ```bash
   cd /path/to/wtlossv5
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   - Copy `.env` file and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

### Running the App

```bash
streamlit run app.py
```

The app will be available at `http://localhost:8501`

## Usage

1. **Upload Report**: Upload an image of your InBody report
2. **Extract Data**: AI will automatically extract your health metrics
3. **Daily Routine**: Describe your current food and exercise habits
4. **Get Recommendations**: Receive personalized activity and diet suggestions
5. **Track Progress**: Use the daily tracker and chatbot for ongoing support

## Project Structure

```
wtlossv5/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (not committed)
├── .gitignore         # Git ignore rules
└── .venv/             # Virtual environment (not committed)
```

## Technologies Used

- **Streamlit**: Web application framework
- **OpenAI GPT-4o**: Vision analysis and AI coaching
- **OpenAI GPT-4o-mini**: Fast recommendations and chat
- **Pillow**: Image processing
- **python-dotenv**: Environment variable management

## Security

- API keys are stored in `.env` file (not committed to version control)
- Sensitive data is handled securely through environment variables

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is for educational and personal use.
