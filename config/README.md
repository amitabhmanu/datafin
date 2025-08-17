# Configuration Guide

This directory contains the centralized configuration system for the DataFin Financial Statement Processing Agent.

## 📁 Files

- **`settings.py`** - Main configuration class with all settings
- **`validate_config.py`** - Configuration validation script
- **`README.md`** - This file

## 🚀 Quick Start

### 1. Copy the environment template
```bash
cp env_example_complete.txt .env
```

### 2. Edit your `.env` file
```bash
# Set your actual API keys
OPENAI_API_KEY=sk-your-actual-key-here
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here

# Customize other settings as needed
DEBUG=true
LOG_LEVEL=DEBUG
```

### 3. Validate your configuration
```bash
python config/validate_config.py
```

## ⚙️ Configuration Categories

### 🔑 API Keys
- **OPENAI_API_KEY** - Required for GPT models
- **ANTHROPIC_API_KEY** - Optional for Claude models

### 🤖 LLM Configuration
- **OPENAI_MODEL** - Default OpenAI model (e.g., "gpt-3.5-turbo")
- **LLM_TEMPERATURE** - Creativity vs consistency (0.0-1.0)
- **MAX_TOKENS_PER_REQUEST** - Maximum tokens per API call
- **MAX_PROMPT_LENGTH** - Maximum prompt length

### 🔄 Retry & Timeout
- **LLM_RETRY_DELAY** - Delay between retries in seconds
- **LLM_MAX_RETRIES** - Maximum retry attempts
- **REQUEST_TIMEOUT** - API request timeout in seconds

### 📁 File & Paths
- **SAMPLE_PDF_PATH** - Path to sample PDF for testing
- **SAMPLE_PDF_PASSWORD** - Password for sample PDF
- **UPLOAD_DIR** - Directory for uploaded files
- **PUBLIC_DIR** - Public assets directory

### 🌐 Server Configuration
- **BACKEND_HOST** - Backend server host
- **BACKEND_PORT** - Backend server port
- **FRONTEND_PORT** - Frontend server port
- **ENABLE_CORS** - Enable CORS support

### ⚡ Processing
- **DEFAULT_CHUNK_SIZE** - Text chunk size for processing
- **MAX_CHUNKS_PER_DOCUMENT** - Maximum chunks per document
- **PROCESSING_BATCH_SIZE** - Batch size for processing

### 📝 Logging
- **LOG_LEVEL** - Logging level (DEBUG, INFO, WARNING, ERROR)
- **DEBUG** - Enable debug mode
- **LOG_TO_FILE** - Log to file instead of console
- **LOG_FILE_PATH** - Path to log file

### 🔒 Security
- **ENABLE_CORS** - Enable CORS for web requests
- **CORS_ORIGINS** - Allowed CORS origins
- **ENABLE_RATE_LIMITING** - Enable API rate limiting
- **RATE_LIMIT_REQUESTS_PER_MINUTE** - Rate limit threshold

## 📖 Usage in Code

### Import the configuration
```python
from config.settings import config

# Access individual settings
api_key = config.OPENAI_API_KEY
model = config.OPENAI_MODEL
temperature = config.LLM_TEMPERATURE

# Or use convenience imports
from config.settings import OPENAI_API_KEY, OPENAI_MODEL
```

### Use configuration methods
```python
# Get OpenAI config as dictionary
openai_config = config.get_openai_config()

# Get server config
server_config = config.get_server_config()

# Validate configuration
issues = config.validate_config()
```

## 🔍 Validation

Run the validation script to check your configuration:

```bash
python config/validate_config.py
```

This will:
- ✅ Check if all required directories exist
- ⚠️  Warn about security issues (like default API keys)
- 🔧 Create missing directories automatically
- 📋 Show current configuration values
- 💡 Provide recommendations for improvements

## 🚨 Security Notes

1. **NEVER commit your `.env` file** to version control
2. **Use different API keys** for development and production
3. **Rotate API keys** regularly
4. **Consider using a secrets management service** in production
5. **The default API key in settings.py is for development only**

## 🔧 Environment Variables

All configuration values can be overridden using environment variables:

```bash
# Set environment variables
export OPENAI_API_KEY="your-key-here"
export DEBUG="true"
export LOG_LEVEL="DEBUG"

# Or use a .env file
echo "OPENAI_API_KEY=your-key-here" > .env
echo "DEBUG=true" >> .env
```

## 📚 Examples

### Development Configuration
```bash
DEBUG=true
LOG_LEVEL=DEBUG
LLM_TEMPERATURE=0.1
ENABLE_CACHE=false
```

### Production Configuration
```bash
DEBUG=false
LOG_LEVEL=WARNING
LLM_TEMPERATURE=0.3
ENABLE_CACHE=true
ENABLE_RATE_LIMITING=true
```

### Testing Configuration
```bash
TEST_MODE=true
MOCK_EXTERNAL_SERVICES=true
LOG_LEVEL=ERROR
```

## 🆘 Troubleshooting

### Common Issues

1. **"Module not found" error**
   - Ensure you're running from the project root directory
   - Check that `config/__init__.py` exists

2. **Configuration not loading**
   - Verify your `.env` file is in the project root
   - Check that `python-dotenv` is installed

3. **Permission errors**
   - Ensure you have write permissions in the project directory
   - Check if directories can be created automatically

### Getting Help

- Run `python config/validate_config.py` for detailed diagnostics
- Check the validation output for specific recommendations
- Ensure all required dependencies are installed

## 📝 Migration from Hardcoded Values

If you're updating existing code to use the configuration system:

### Before (Hardcoded)
```python
api_key = "sk-proj-..."
model = "gpt-3.5-turbo"
temperature = 0.3
```

### After (Configuration)
```python
from config.settings import config

api_key = config.OPENAI_API_KEY
model = config.OPENAI_MODEL
temperature = config.LLM_TEMPERATURE
```

### Or use convenience imports
```python
from config.settings import OPENAI_API_KEY, OPENAI_MODEL, LLM_TEMPERATURE

api_key = OPENAI_API_KEY
model = OPENAI_MODEL
temperature = LLM_TEMPERATURE
```
