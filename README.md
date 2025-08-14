# Gmail Knowledge Graph Builder

Transform your Gmail inbox into a searchable knowledge graph using LLM Graph Transformer and Neo4j.

## 🎯 Project Goal

This project extracts emails from Gmail and builds a knowledge graph that enables:
- **Entity Discovery**: Identify people, organizations, and topics from emails
- **Relationship Mapping**: Understand connections between entities
- **Intelligent Search**: Query the graph for complex relationships
- **Email Insights**: Discover patterns and connections in your email history

## 🏗️ Architecture

```
Gmail API → Email Processing → LLM Graph Transformer → Neo4j Database
```

### Core Components

1. **Gmail Connector** (`gmail_client.py`)
   - OAuth2 authentication with Gmail API
   - Email fetching with pagination
   - Rate limiting and error handling

2. **Email Processor** (`email_processor.py`)
   - Email content extraction and cleaning
   - Metadata normalization
   - Document preparation for LLM

3. **Graph Builder** (`graph_builder.py`)
   - LLM Graph Transformer integration
   - Entity and relationship extraction
   - Graph schema management

4. **Neo4j Manager** (`neo4j_manager.py`)
   - Database connection and management
   - Graph document import
   - Query interface

5. **Configuration** (`config.py`)
   - Environment variables management
   - Settings validation
   - Credential handling

## 📊 Graph Schema

### Nodes
- **Person**: Email senders, recipients, mentioned people
- **Organization**: Companies, institutions, domains
- **Topic**: Email subjects, key themes, categories
- **Email**: Individual email messages
- **Date**: Temporal information

### Relationships
- **SENT_TO**: Person → Email (sender)
- **RECEIVED_FROM**: Email → Person (recipient)
- **MENTIONS**: Email → Person/Organization
- **RELATED_TO**: Email → Topic
- **SENT_ON**: Email → Date
- **WORKS_AT**: Person → Organization

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- Neo4j database (local or Aura)
- Gmail account with API access
- OpenAI API key (or compatible LLM)

### Installation

1. **Clone and setup environment**
   ```bash
   git clone <repository>
   cd gmail-graph-rag
   uv sync
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

3. **Setup Gmail API**
   - Create Google Cloud project
   - Enable Gmail API
   - Download OAuth2 credentials

4. **Setup Neo4j**
   - Install Neo4j Desktop or use Aura
   - Note connection details

### Usage

```python
from gmail_graph_builder import GmailGraphBuilder

# Initialize the builder
builder = GmailGraphBuilder()

# Build knowledge graph from recent emails
builder.build_graph_from_recent_emails(days=30)

# Query the graph
results = builder.query_graph("Who did I email about project X?")
```

## 📁 Project Structure

```
gmail-graph-rag/
├── src/
│   ├── __init__.py
│   ├── gmail_client.py      # Gmail API integration
│   ├── email_processor.py   # Email processing logic
│   ├── graph_builder.py     # LLM Graph Transformer
│   ├── neo4j_manager.py     # Neo4j operations
│   └── config.py           # Configuration management
├── tests/
│   └── test_*.py           # Unit tests
├── data/
│   └── credentials/        # OAuth2 credentials
├── .env.example           # Environment template
├── requirements.txt       # Dependencies
└── README.md             # This file
```

## 🔧 Configuration

### Environment Variables
```bash
# Gmail API
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret
GMAIL_REFRESH_TOKEN=your_refresh_token

# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=password

# LLM
OPENAI_API_KEY=your_openai_key
LLM_MODEL=gpt-4
```

## 🧪 Testing

```bash
# Run tests
uv run pytest

# Run with coverage
uv run pytest --cov=src
```

## 📈 Roadmap

- [ ] Basic Gmail integration
- [ ] LLM Graph Transformer setup
- [ ] Neo4j integration
- [ ] Email processing pipeline
- [ ] Graph query interface
- [ ] Web UI for visualization
- [ ] Incremental updates
- [ ] Advanced analytics

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes with tests
4. Submit pull request

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- [LangChain LLM Graph Transformer](https://medium.com/data-science/building-knowledge-graphs-with-llm-graph-transformer-a91045c49b59)
- Neo4j for graph database
- Google Gmail API
