# DataFin - Financial Statement Data Extraction Tool - Design Document

## 1. System Overview

The DataFin Financial Statement Data Extraction Tool is designed to extract structured data from financial statement PDF files using a combination of PDF processing libraries and Large Language Models (LLMs). The system handles password-protected files and various content formats to produce consistent JSON output.

## 2. Architecture

### 2.1 High-Level Architecture
```
PDF File → PDF Extractor → Text Processor → LLM Processor → Structured JSON
```

### 2.2 Component Breakdown

#### PDF Extractor Module (`src/pdf_extractor/`)
- **PDFReader**: Handles password-protected PDFs using PyPDF2/pymupdf
- **TextExtractor**: Extracts text from different content types
- **TableExtractor**: Specialized extraction for tabular data
- **LayoutAnalyzer**: Identifies document structure and formatting

#### LLM Processor Module (`src/llm_processor/`)
- **LLMClient**: Interface with OpenAI/Anthropic APIs
- **PromptEngineer**: Creates structured prompts for data extraction
- **ResponseParser**: Parses LLM responses into JSON format
- **DataValidator**: Validates extracted data structure

#### Configuration Module (`config/`)
- **Settings**: Environment variables and API keys
- **LLMConfig**: Model parameters and prompt templates
- **ExtractionConfig**: PDF processing parameters

## 3. Technical Design

### 3.1 PDF Processing Strategy
1. **Password Handling**: Try to open PDF with provided password
2. **Content Detection**: Identify text blocks, tables, and images
3. **Text Extraction**: Extract raw text while preserving structure
4. **Format Preservation**: Maintain bullet points, numbering, and indentation

### 3.2 LLM Integration Strategy
1. **Prompt Engineering**: Create structured prompts for consistent extraction
2. **Context Management**: Provide relevant context about document type
3. **Output Formatting**: Specify exact JSON schema for output
4. **Error Handling**: Handle LLM failures gracefully

### 3.3 Data Flow
```
Input PDF → Password Check → Text Extraction → Content Analysis → LLM Processing → JSON Output
```

## 4. Data Models

### 4.1 PDF Document Model
```python
class PDFDocument:
    file_path: str
    password: Optional[str]
    content: Dict[str, Any]
    metadata: Dict[str, Any]
```

### 4.2 Extraction Result Model
```python
class ExtractionResult:
    document_id: str
    extracted_text: str
    structured_data: Dict[str, Any]
    confidence_score: float
    extraction_metadata: Dict[str, Any]
```

### 4.3 LLM Response Model
```python
class LLMResponse:
    raw_response: str
    parsed_json: Dict[str, Any]
    validation_status: bool
    error_messages: List[str]
```

## 5. Error Handling

### 5.1 PDF Processing Errors
- Invalid password
- Corrupted PDF files
- Unsupported PDF versions
- Permission issues

### 5.2 LLM Processing Errors
- API rate limits
- Invalid responses
- Network timeouts
- Model unavailability

### 5.3 Data Validation Errors
- Missing required fields
- Invalid data types
- Schema violations

## 6. Configuration Management

### 6.1 Environment Variables
- `OPENAI_API_KEY`: OpenAI API key
- `ANTHROPIC_API_KEY`: Anthropic API key
- `LLM_MODEL`: Default model to use
- `MAX_TOKENS`: Maximum tokens for LLM responses
- `TEMPERATURE`: LLM response randomness

### 6.2 PDF Processing Settings
- `EXTRACTION_TIMEOUT`: Maximum processing time
- `MAX_FILE_SIZE`: Maximum PDF file size
- `SUPPORTED_FORMATS`: List of supported PDF versions

## 7. Security Considerations

### 7.1 API Key Management
- Store keys in environment variables
- Never commit keys to version control
- Use secure key rotation practices

### 7.2 File Handling
- Validate file types and sizes
- Sanitize file paths
- Implement access controls

### 7.3 Data Privacy
- Process sensitive documents securely
- Implement data retention policies
- Audit data access logs

## 8. Performance Considerations

### 8.1 PDF Processing
- Implement caching for processed documents
- Use async processing for large files
- Optimize memory usage for large PDFs

### 8.2 LLM Processing
- Batch similar requests
- Implement retry logic with exponential backoff
- Cache common extraction patterns

## 9. Testing Strategy

### 9.1 Unit Tests
- PDF extraction functions
- LLM response parsing
- Data validation logic

### 9.2 Integration Tests
- End-to-end PDF processing
- LLM API integration
- Error handling scenarios

### 9.3 Performance Tests
- Large file processing
- Concurrent request handling
- Memory usage optimization

## 10. Deployment Considerations

### 10.1 Dependencies
- Python 3.8+
- PDF processing libraries
- LLM API clients
- Data validation libraries

### 10.2 Environment Setup
- Virtual environment isolation
- Dependency management with pip
- Configuration file management

### 10.3 Monitoring
- Processing success rates
- Performance metrics
- Error tracking and alerting
