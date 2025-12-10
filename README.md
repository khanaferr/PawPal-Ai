# 🐾 PawPal: AI Vet & Adoption Center

A comprehensive AI-powered pet adoption and veterinary assistant system implementing RAG (Retrieval-Augmented Generation) and Multi-Agent Workflows.

## 📋 Features

### 1. **RAG Implementation**
- Document loading from multiple formats (PDF, TXT, DOCX, CSV, JSON, XLSX, MD)
- Intelligent text chunking with overlap
- Semantic embeddings using Sentence Transformers
- Vector database storage with ChromaDB
- Context-aware retrieval and response generation

### 2. **Multi-Agent Workflow**
The system implements multiple agent patterns:

- **Router Agent Pattern**: Intelligently classifies and routes queries to specialized agents
- **Adoption Agent**: Tool-using agent that searches pet database using extracted parameters
- **Vet Agent**: RAG-based agent providing medical advice from uploaded documents
- **Statistics Agent**: Provides database insights and analytics
- **Sequential Orchestrator Pattern**: Coordinates multiple agents in sequence with confidence scoring

### 3. **Python Data Structures**
- Extensive use of **dictionaries** for data organization (pet database, statistics, metadata)
- **List comprehensions** for efficient data processing and filtering
- **Dictionary comprehensions** for data transformations

### 4. **Interactive Streamlit UI**
- **Chat Interface**: Real-time conversation with the AI assistant
- **File Uploader**: Upload veterinary documents for RAG
- **Sliders**: Adjustable chunk size, overlap, and top-k parameters
- **Selectboxes**: Model selection, species/energy/size filters
- **Expanders**: Advanced settings, statistics details
- **Metrics**: Display system status and database statistics
- **Tabs**: Organized interface with Chat, Database, and About sections
- **Containers**: Structured layout for pet cards

## 🚀 Installation

1. **Clone or navigate to the project directory**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**:
   - Create a `.env` file in the project root
   - Add your DeepSeek API key:
   ```
   DEEPSEEK_API_KEY=your_deepseek_api_key_here
   ```
   - Or use OpenAI API key:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```
   - The `.env` file is already in `.gitignore` to keep your key secure

4. **Run the application**:
```bash
streamlit run app.py
```

## 📁 Project Structure

```
py_pal/
├── app.py                    # Main Streamlit application
├── agent_workflow.py         # Multi-agent workflow system
├── pawpal_db.py              # Pet database with dictionaries
├── rag_loading.py            # Document loading module
├── rag_chunking.py           # Text chunking module
├── rag_embedding.py          # Embedding generation module
├── rag_vector_db.py          # Vector database management
├── rag_similarity.py         # Semantic search module
├── rag_prompt.py             # Prompt preparation module
├── rag_call_llm.py           # LLM API calls
└── rag_utils.py              # Compatibility wrapper
```

## 🎯 Usage

### 1. **Setup**
- Enter your API key (OpenAI or DeepSeek) in the sidebar
- Optionally adjust advanced settings (chunk size, overlap, etc.)

### 2. **Index Documents**
- Upload veterinary documents (PDF, TXT, DOCX) using the file uploader
- Click "Index Documents" to process and store them in the vector database
- Wait for confirmation that documents are indexed

### 3. **Chat**
- Ask questions about pet adoption (e.g., "I want a high-energy dog")
- Ask veterinary questions (e.g., "What are symptoms of poisoning in dogs?")
- Request statistics (e.g., "Show me database statistics")

### 4. **Browse Database**
- Use the "Database" tab to filter and browse available pets
- Filter by species, energy level, and size
- View detailed pet information

## 🔧 Configuration

### API Keys
- Supports OpenAI API keys
- Supports DeepSeek API keys (automatically detected)

### Models
- Default: `deepseek-chat`

### RAG Parameters
- **Chunk Size**: 200-1000 characters (default: 500)
- **Chunk Overlap**: 0-200 characters (default: 50)
- **Top K Results**: 1-10 chunks (default: 4)

## 🧠 Multi-Agent Patterns Explained

### Pattern 1: Router Agent
The router agent analyzes user queries and routes them to the appropriate specialist:
- **ADOPTION** → Adoption Agent
- **MEDICAL** → Vet Agent (RAG-based)
- **STATISTICS** → Statistics Agent

### Pattern 2: Sequential Orchestrator
Coordinates agents in sequence:
1. Route query to appropriate agent
2. Execute specialized agent
3. Enrich response if confidence is low

### Pattern 3: Tool-Using Agent (Adoption Agent)
- Extracts parameters from natural language
- Uses Python functions (tools) to search database
- Returns formatted results

### Pattern 4: RAG-Based Agent (Vet Agent)
- Retrieves relevant context from vector database
- Generates context-aware responses
- Handles cases with no relevant context

## 📊 Data Structures Usage

### Dictionaries
- Pet database structure
- Statistics aggregation
- Metadata storage
- Routing maps
- Configuration settings

### List Comprehensions
- File filtering
- Data transformation
- Chunk processing
- Result formatting
- Statistics calculation

## 🛠️ Technologies

- **Streamlit**: Interactive web interface
- **OpenAI API**: LLM integration
- **ChromaDB**: Vector database
- **Sentence Transformers**: Embedding generation
- **PyPDF2**: PDF processing
- **python-docx**: Word document processing
- **pandas**: Data manipulation

## 📝 Notes

- The vector database persists in `./chroma_persist/` directory
- Uploaded files are temporarily stored during indexing
- The pet database is in-memory (defined in `pawpal_db.py`)
- All agents use the same LLM API key

## 🐛 Troubleshooting

1. **API Key Error**: Ensure you've entered a valid API key
2. **No Documents Found**: Upload documents before asking medical questions
3. **Indexing Fails**: Check file formats (PDF, TXT, DOCX supported)
4. **Import Errors**: Ensure all dependencies are installed

## 📄 License

This project is for educational purposes.

