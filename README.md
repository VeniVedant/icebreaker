# 🧊 LinkedIn Icebreaker Bot

An AI-powered assistant that generates personalized icebreakers and conversation starters based on LinkedIn profiles. Built with Google Gemini and LlamaIndex, it helps make professional introductions more personal and engaging.

## 🌟 Features

- **LinkedIn Profile Analysis**: Extract professional data using Tavily Search, ProxyCurl API, or use local mock data.
- **AI-Powered Insights**: Generate interesting facts about a person's career and education using Google Gemini.
- **Personalized Q&A**: Answer specific questions about the person's background using a RAG pipeline.
- **Two Interfaces**: Command-line tool for quick usage and a clean, modern web UI built with Gradio.
- **Flexible**: Use mock data for testing or connect to real LinkedIn profiles via APIs.

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Google API Key (for Gemini LLM and Embeddings)
- Tavily API Key (for web search extraction)
- (Optional) ProxyCurl API Key as a fallback

### Installation

1. Clone the repository:
```bash
git clone https://github.com/your-username/icebreaker.git
cd icebreaker
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
Create a `.env` file in the root directory (you can copy `.env.example`):
```bash
cp .env.example .env
```
Add your API keys to the `.env` file:
```
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key
PROXYCURL_API_KEY=your_proxycurl_api_key
```

### Using the Command Line Interface

Run the bot using the terminal:

```bash
# Use local mock data (no Tavily/ProxyCurl API key needed, only Google API Key for LLM)
python main.py --mock

# OR use a real LinkedIn profile
python main.py --url "https://www.linkedin.com/in/username/"
```

### Using the Web Interface

Launch the Gradio web app:

```bash
python app.py
```

Then open your browser to the URL shown in the terminal (typically `http://127.0.0.1:5000`).

## 🧠 How It Works

The Icebreaker Bot uses a Retrieval-Augmented Generation (RAG) pipeline:

1. **Data Extraction**: LinkedIn profile data is retrieved via Tavily Search, ProxyCurl API, or local mock data.
2. **Text Processing**: Profile data is processed and split into manageable chunks using LlamaIndex.
3. **Vector Embedding**: Text chunks are converted to vector embeddings using Google Gemini embeddings.
4. **Storage**: Embeddings are stored in a local LlamaIndex vector store.
5. **Query & Generation**: When asked a question, relevant profile sections are retrieved, and a Google Gemini LLM generates contextually accurate responses.

## 🛠️ Project Structure

```
icebreaker/
├── .env                       # Environment variables (API keys)
├── requirements.txt           # Python dependencies
├── config.py                  # Configuration settings
├── mock_data.json             # Sample profile data for testing
├── modules/
│   ├── __init__.py
│   ├── data_extraction.py     # LinkedIn profile data extraction
│   ├── data_processing.py     # Data splitting and indexing
│   ├── llm_interface.py       # LLM setup and interaction
│   └── query_engine.py        # Query processing and response generation
├── app.py                     # Gradio web interface
└── main.py                    # CLI application
```

## 📝 Examples

Here are some example questions you can ask the bot about a profile:

- "What is this person's current job title?"
- "Where did they get their education?"
- "What skills do they have related to machine learning?"
- "How long have they been working at their current company?"
- "What was their career progression?"

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.
