# QWEN.md

This file provides guidance to Qwen Code when working with code in this repository.

## Project Overview

This is a **terminal application** that transforms Gmail emails into a searchable knowledge graph using LLM Graph Transformer and Neo4j. The application works in two phases:

### Phase 1: Gmail → Neo4j Pipeline
```
Gmail API → Email Processing → LLM Graph Transformer → Neo4j Database
```

### Phase 2: LLM Agent Query Interface (Planned)
```
User Query → Pydantic AI Agent → Neo4j Cypher → Results → Natural Language Response
```

## Core Components

1. **Gmail Client** (`src/gmail_client.py`): OAuth2 authentication and email fetching with pagination/rate limiting
2. **Email Processor** (`src/email_processor.py`): Content extraction, cleaning, and document preparation 
3. **Graph Builder** (`src/graph_builder.py`): LLM Graph Transformer integration for entity/relationship extraction
4. **Neo4j Manager** (`src/neo4j_manager.py`): Database operations and graph document import
5. **Config** (`src/config.py`): Pydantic-based settings management with `.env` support

## Graph Schema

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

## Development Commands

This project uses `uv` as the package manager:

```bash
# Install dependencies and sync environment
uv sync

# Run the main demonstration script
uv run python example.py

# Run specific phase scripts
uv run python scripts/phase1_gmail_to_neo4j.py
uv run python scripts/phase2_agent_demo.py

# Run tests
uv run pytest
uv run pytest --cov=src  # with coverage

# Code formatting and linting
uv run black src/
uv run isort src/
uv run flake8 src/

# Run individual tests
uv run pytest tests/test_specific_module.py::test_function_name
```

## Project Structure

```
gmail-graph-rag/
├── scripts/                    # Terminal application scripts
│   ├── phase1_gmail_to_neo4j.py  # Main pipeline script
│   └── phase2_agent_demo.py       # Future: Pydantic AI agent
├── src/                        # Core library modules
│   ├── __init__.py
│   ├── gmail_client.py         # Gmail API integration
│   ├── email_processor.py      # Email processing logic
│   ├── graph_builder.py        # LLM Graph Transformer
│   ├── neo4j_manager.py        # Neo4j operations
│   └── config.py              # Configuration management
├── tests/                      # Unit tests
│   ├── test_config.py
│   └── test_email_processor.py
├── data/                       # Data directory (likely for credentials)
├── example.py                  # Demonstration script
├── pyproject.toml              # UV project configuration
├── requirements.txt            # Dependencies list
└── README.md                   # Project documentation
```

## Configuration

Copy `env.example` to `.env` and configure the following required variables:

- `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET` - Gmail API credentials from Google Cloud Console
- `NEO4J_PASSWORD` - Neo4j database password  
- `OPENAI_API_KEY` - OpenAI API key

Optional variables:
- `NEO4J_URI` (default: bolt://localhost:7687)
- `LLM_MODEL` (default: gpt-4)
- `MAX_EMAILS_PER_BATCH` (default: 100)
- `EMAIL_FETCH_DAYS` (default: 30)

## Terminal Application Design

This is designed as a terminal application with:
- Progress tracking with descriptive messages
- No GUI interface - all interactions via command line
- Rich terminal output with emojis and status indicators
- Batch processing with progress indicators
- Error handling with clear terminal feedback

## Testing

Tests are located in `/tests` directory using pytest. Test files follow `test_*.py` naming convention. The testing approach uses:
- Pytest for test framework
- Mocking for environment variables
- Unit tests for individual components
- Coverage reporting available with `--cov=src` flag

## Development Workflow

1. Set up environment with `uv sync`
2. Configure `.env` file with required credentials
3. Run `uv run python example.py` for a quick demo
4. Run `uv run python scripts/phase1_gmail_to_neo4j.py` for the full pipeline
5. Test with `uv run pytest`