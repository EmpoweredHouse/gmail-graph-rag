# Gmail Knowledge Graph Builder

Transform your Gmail inbox into a searchable knowledge graph using LLM Graph Transformer and Neo4j via terminal applications.

## 🎯 Project Goal

This **terminal application** extracts emails from Gmail and builds a knowledge graph in two phases:

**Phase 1**: Gmail → Neo4j Pipeline
- **Entity Discovery**: Identify people, organizations, and topics from emails
- **Relationship Mapping**: Understand connections between entities
- **Graph Storage**: Store structured data in Neo4j for analysis
- **📧 Email Content Storage**: Store full email content for relationship verification
- **🔗 Source Tracking**: Link all entities and relationships back to source emails

**Phase 2**: LLM Agent Interface (Future)
- **Natural Language Queries**: Ask questions about your email data
- **Intelligent Search**: Query the graph using Pydantic AI agents
- **Email Insights**: Discover patterns and connections in your email history

## 🏗️ Architecture

### Phase 1: Data Pipeline
```
Gmail API → Email Processing → LLM Graph Transformer → Neo4j Database (with Email Content)
```

### Phase 2: Query Interface (Planned)
```
User Query → Pydantic AI Agent → Neo4j Cypher → Results → Natural Language Response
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
   - **Email content preservation** for verification

4. **Neo4j Manager** (`neo4j_manager.py`)
   - Database connection and management
   - Graph document import with email content
   - **Source tracking** for all entities and relationships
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
- **Email**: Individual email messages (with full content)
- **Date**: Temporal information

### Node Properties
- **All nodes**: `source_email_id` - Links back to source email
- **Email nodes**: 
  - `body` - Full email content
  - `source_subject` - Original subject
  - `source_sender` - Original sender
  - `source_recipient` - Original recipient
  - `source_date` - Original date
  - `source_thread_id` - Thread ID

### Relationships
- **SENT_TO**: Person → Email (sender)
- **RECEIVED_FROM**: Email → Person (recipient)
- **MENTIONS**: Email → Person/Organization
- **RELATED_TO**: Email → Topic
- **SENT_ON**: Email → Date
- **WORKS_AT**: Person → Organization
- **All relationships**: `source_email_id` - Links back to source email

## 🔍 Relationship Verification

The system now stores **full email content** and **source tracking** to help you verify the accuracy of extracted relationships:

### ✅ What You Can Now Do:
- **Verify Relationships**: See the actual email content that created each relationship
- **Debug LLM Output**: Understand why the LLM made specific connections
- **Quality Assurance**: Ensure the knowledge graph accurately represents your emails
- **Context Analysis**: Get full context for any entity or relationship

### 📧 Example Queries for Verification:

```cypher
// Find all relationships for a person with email context
MATCH (p:Person {name: 'John Smith'})-[r]->(target)
WHERE r.source_email_id IS NOT NULL
MATCH (e:Email {id: r.source_email_id})
RETURN p.name, type(r), target.name, e.subject, e.body

// Verify if a relationship makes sense
MATCH (p:Person {name: 'Sarah'})-[r:WORKS_AT]->(o:Organization {name: 'TechCorp'})
WHERE r.source_email_id IS NOT NULL
MATCH (e:Email {id: r.source_email_id})
RETURN e.subject, e.body

// Find all emails that mention a specific organization
MATCH (o:Organization {name: 'TechCorp'})
MATCH (e:Email)
WHERE e.body CONTAINS o.name
RETURN e.subject, e.body

// Find all relationships created from a specific email
MATCH (a)-[r]->(b)
WHERE r.source_email_id = 'msg_123'
MATCH (e:Email {id: r.source_email_id})
RETURN a.name, type(r), b.name, e.subject
```

### 🛠️ Testing Tools:

```bash
# Test if email content is being stored
uv run python test_email_content_storage.py

# Show email context and verify relationships
uv run python show_email_context_with_content.py
```

## ⚡ Performance Improvements

The system now includes **parallel processing** that can speed up email processing by **3-5x**:

### Speed Improvements
- **Before**: 100 emails in ~34 minutes (2062 seconds)
- **After**: 100 emails in ~7-11 minutes (with 3-5 parallel workers)
- **Speedup**: 3-5x faster processing

### How It Works
- **Parallel LLM Processing**: Multiple batches processed simultaneously
- **Thread-Safe Design**: Each worker gets its own LLM instance
- **Smart Rate Limiting**: Respects API limits while maximizing throughput
- **Configurable Workers**: Adjust `PARALLEL_WORKERS` based on your API plan

### Configuration
```bash
# For Anthropic (conservative rate limits)
PARALLEL_WORKERS=3

# For OpenAI (higher rate limits)
PARALLEL_WORKERS=5

# Test performance improvements
uv run python scripts/performance_test.py
```

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- Neo4j database (local or Aura)
- Gmail account with API access
- LLM API key (OpenAI or Anthropic Claude)

### Installation

1. **Clone and setup environment**
   ```bash
   git clone <repository>
   cd gmail-graph-rag
   uv sync
   
   # If using Claude/Anthropic models, install additional dependency:
   uv add langchain-anthropic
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

**Phase 1: Build the Knowledge Graph**
```bash
# 🚀 ONE COMMAND DOES EVERYTHING - Build complete graph with descriptions and email content!
uv run python scripts/gmail_graph_manager.py build

# ⚡ Fast mode - Skip node enhancement for quicker processing
uv run python scripts/gmail_graph_manager.py build --skip-enhancement

# 🔍 Debug and analyze your graph
uv run python scripts/gmail_graph_manager.py debug

# ✨ Further enhance descriptions (optional)
uv run python scripts/gmail_graph_manager.py enhance

# 🧪 Test performance
uv run python scripts/gmail_graph_manager.py test

# 🗑️ Clear database (if needed)
uv run python scripts/gmail_graph_manager.py clear

# 📖 Show help
uv run python scripts/gmail_graph_manager.py help

# Or use the example demonstration
uv run python example.py
```

**Testing Email Content Storage:**
```bash
# Test if email content is being stored properly
uv run python test_email_content_storage.py

# Show email context and verify relationships
uv run python show_email_context_with_content.py
```

**Phase 2: Query with AI Agent** (Future)
```bash
uv run python scripts/phase2_agent_demo.py
```

## 📁 Project Structure

```
gmail-graph-rag/
├── scripts/                    # Terminal applications
│   ├── phase1_gmail_to_neo4j.py  # Main pipeline script
│   └── phase2_agent_demo.py       # Future: Pydantic AI agent
├── src/                        # Core library modules
│   ├── __init__.py
│   ├── gmail_client.py         # Gmail API integration
│   ├── email_processor.py      # Email processing logic
│   ├── graph_builder.py        # LLM Graph Transformer
│   ├── neo4j_manager.py        # Neo4j operations
│   └── config.py              # Configuration management
├── tests/
│   └── test_*.py              # Unit tests
├── data/
│   └── credentials/           # OAuth2 credentials
├── example.py                 # Demonstration script
├── test_email_content_storage.py    # Test email content storage
├── show_email_context_with_content.py # Show email context
├── .env.example              # Environment template
├── pyproject.toml            # UV project configuration
└── README.md                # This file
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

# LLM (OpenAI or Anthropic)
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your_anthropic_key
LLM_MODEL=claude-3-5-sonnet-20241022

# Alternative: OpenAI
# LLM_PROVIDER=openai  
# OPENAI_API_KEY=your_openai_key
# LLM_MODEL=gpt-4

# Smart Email Filtering (reduces noise by 60-80%)
BUSINESS_DOMAINS=yourcompany.com,partner.com
EXCLUDE_AUTOMATED=true
EXCLUDE_GMAIL_CATEGORIES=true
REQUIRE_ATTACHMENTS=false
EXCLUDE_PATTERNS=unsubscribe,newsletter,promotion,% off

# Performance Settings (⚡ Speed up processing by 3-5x!)
PARALLEL_WORKERS=3
SKIP_NODE_ENHANCEMENT=false  # Set to true for faster processing without descriptions
```

### 🎯 Smart Email Filtering

The system includes intelligent filtering to focus on business-relevant emails while excluding noise:

- **Gmail Categories**: Automatically excludes promotions, social media, updates, and spam
- **Automated Emails**: Filters out noreply/no-reply system messages  
- **Business Domains**: Prioritizes emails from/to specified company domains
- **Subject Patterns**: Excludes emails with marketing keywords (unsubscribe, newsletter, etc.)
- **Attachment Focus**: Optionally process only emails with attachments (often more important)

This filtering typically reduces email volume by 60-80% while preserving important business communications.

## ⚡ Performance Optimizations

The system includes several performance optimizations to handle large email volumes efficiently:

### 🚀 Fast Mode
Skip node enhancement for significantly faster processing:
```bash
uv run python scripts/gmail_graph_manager.py build --skip-enhancement
```

### 📦 Batch Processing
- **Optimized Enhancement**: Processes multiple nodes in a single API call instead of individual calls
- **Rate Limiting**: Built-in delays to avoid API rate limits
- **Parallel Processing**: Uses multiple workers for concurrent email processing
- **Smart Batching**: Automatically calculates optimal batch sizes

### 📊 Performance Comparison
- **With Enhancement**: ~2-3 minutes for 100 emails (includes personalized descriptions)
- **Fast Mode**: ~30-60 seconds for 100 emails (basic graph without descriptions)
- **Speedup**: 3-5x faster processing in fast mode

## 🔍 Quality Assurance & Verification

### Email Content Storage
The system now stores **full email content** in the database, enabling:

- **Relationship Verification**: See the actual email content that created each relationship
- **LLM Output Validation**: Understand why the LLM made specific connections
- **Context Analysis**: Get full context for any entity or relationship
- **Debugging**: Troubleshoot incorrect or missing relationships

### Source Tracking
Every entity and relationship is linked back to its source email:

- **Traceability**: Know exactly which email created each piece of information
- **Audit Trail**: Track the origin of all graph data
- **Quality Control**: Verify the accuracy of extracted information

### Testing Tools
Built-in tools to verify the quality of your knowledge graph:

```bash
# Test email content storage
uv run python test_email_content_storage.py

# Show email context and verify relationships  
uv run python show_email_context_with_content.py
```

## 🧪 Testing & Development

```bash
# Install dependencies
uv sync

# Run tests
uv run pytest

# Run with coverage
uv run pytest --cov=src

# Format code
uv run black src/
uv run isort src/

# Test email content storage
uv run python test_email_content_storage.py
```

## 📈 Roadmap

**Phase 1: Gmail → Neo4j Pipeline** ✅
- [x] Basic Gmail integration
- [x] LLM Graph Transformer setup
- [x] Neo4j integration
- [x] Email processing pipeline
- [x] Terminal application with progress tracking
- [x] **Email content storage for verification** ✅
- [x] **Source tracking for all entities and relationships** ✅

**Phase 2: Advanced Email Filtering** (Future)
- [ ] LLM-powered email classification for content analysis
- [ ] Machine learning-based sender reputation scoring
- [ ] User feedback loop to improve filtering accuracy
- [ ] Advanced subject line pattern recognition

**Phase 3: LLM Agent Interface** (Future)
- [ ] Pydantic AI agent setup
- [ ] Natural language query interface
- [ ] Advanced graph analytics
- [ ] Incremental updates
- [ ] Query result caching

## 🤖 LLM Model Support

The system supports both OpenAI and Anthropic Claude models:

**OpenAI Models** (built-in support):
- `gpt-4` - Most capable, slower, higher cost
- `gpt-4-turbo` - Fast and capable
- `gpt-3.5-turbo` - Fast and cost-effective

**Anthropic Claude Models** (requires `uv add langchain-anthropic`):
- `claude-3-5-sonnet-20241022` - Excellent balance of capability and speed ⭐ **Recommended**
- `claude-3-5-haiku-20241022` - Fast and cost-effective
- `claude-3-opus-20240229` - Most capable, slower

**Configuration:**
```bash
# For Claude (recommended)
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your_key
LLM_MODEL=claude-3-5-sonnet-20241022

# For OpenAI
LLM_PROVIDER=openai
OPENAI_API_KEY=your_key  
LLM_MODEL=gpt-4
```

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
