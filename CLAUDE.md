# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

This project uses `uv` as the package manager for a terminal-based Gmail Knowledge Graph Builder:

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

# Code formatting and linting (when available)
uv run black src/
uv run isort src/
uv run flake8 src/

# Run individual tests
uv run pytest tests/test_specific_module.py::test_function_name
```

## Architecture Overview

This is a **terminal application** that builds a Gmail Knowledge Graph in two phases:

### Phase 1: Gmail → Neo4j Pipeline
```
Gmail API → Email Processing → LLM Graph Transformer → Neo4j Database
```

### Phase 2: LLM Agent Query Interface (Planned)
```
User Query → Pydantic AI Agent → Neo4j Cypher → Results → Natural Language Response
```

### Key Components (Phase 1)

1. **Gmail Client** (`src/gmail_client.py`): OAuth2 authentication and email fetching with pagination/rate limiting
2. **Email Processor** (`src/email_processor.py`): Content extraction, cleaning, and document preparation 
3. **Graph Builder** (`src/graph_builder.py`): LLM Graph Transformer integration for entity/relationship extraction
4. **Neo4j Manager** (`src/neo4j_manager.py`): Database operations and graph document import
5. **Config** (`src/config.py`): Pydantic-based settings management with `.env` support

### Graph Schema
- **Nodes**: Person, Organization, Topic, Email, Date
- **Relationships**: SENT_TO, RECEIVED_FROM, MENTIONS, RELATED_TO, SENT_ON, WORKS_AT

## Terminal Application Design

This is designed as a terminal application with:
- Progress tracking with descriptive messages
- No GUI interface - all interactions via command line
- Rich terminal output with emojis and status indicators
- Batch processing with progress indicators
- Error handling with clear terminal feedback

## Configuration

Copy `env.example` to `.env` and configure:

Required variables:
- `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET` - Gmail API credentials from Google Cloud Console
- `NEO4J_PASSWORD` - Neo4j database password  
- `LLM_PROVIDER` - Either "openai" or "anthropic"
- `OPENAI_API_KEY` - OpenAI API key (if using OpenAI)
- `ANTHROPIC_API_KEY` - Anthropic API key (if using Claude)

Optional variables:
- `NEO4J_URI` (default: bolt://localhost:7687)
- `LLM_MODEL` (default: gpt-4 for OpenAI, claude-3-5-sonnet-20241022 for Anthropic)
- `MAX_EMAILS_PER_BATCH` (default: 100)
- `EMAIL_FETCH_DAYS` (default: 30)

**LLM Support:**
- OpenAI: gpt-4, gpt-4-turbo, gpt-3.5-turbo (built-in)
- Anthropic: claude-3-5-sonnet-20241022, claude-3-5-haiku-20241022 (requires `uv add langchain-anthropic`)

## Project Structure

```
scripts/                    # Terminal application scripts
├── phase1_gmail_to_neo4j.py  # Main pipeline script
└── phase2_agent_demo.py       # Future: Pydantic AI agent

src/                        # Core library modules
├── gmail_client.py         # Gmail API integration
├── email_processor.py      # Email processing logic
├── graph_builder.py        # LLM Graph Transformer
├── neo4j_manager.py        # Neo4j operations
└── config.py              # Configuration management
```

## Testing

Tests are located in `/tests` directory using pytest. Test files follow `test_*.py` naming convention.