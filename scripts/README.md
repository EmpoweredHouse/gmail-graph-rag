# Scripts Directory

This directory contains the main script for managing your Gmail Knowledge Graph.

## 🚀 Main Script

### `gmail_graph_manager.py` - All-in-One Graph Manager

This is the **only script you need** to manage your Gmail Knowledge Graph. It combines all functionality into one easy-to-use interface.

#### Usage

```bash
uv run python scripts/gmail_graph_manager.py [command]
```

#### Commands

| Command | Description | Use Case |
|---------|-------------|----------|
| `build` | Build knowledge graph from Gmail emails | Initial setup, processing new emails |
| `debug` | Analyze and debug the current graph | Check graph health, find issues |
| `enhance` | Enhance node descriptions | Improve existing nodes with better descriptions |
| `test` | Test performance improvements | Verify configuration, check speed |
| `clear` | Clear the database | Start fresh, remove all data |
| `help` | Show help message | Get usage information |

#### Examples

```bash
# Build your knowledge graph
uv run python scripts/gmail_graph_manager.py build

# Check the health of your graph
uv run python scripts/gmail_graph_manager.py debug

# Improve node descriptions
uv run python scripts/gmail_graph_manager.py enhance

# Test your setup
uv run python scripts/gmail_graph_manager.py test

# Clear everything and start fresh
uv run python scripts/gmail_graph_manager.py clear

# Get help
uv run python scripts/gmail_graph_manager.py help
```

## 🎯 Typical Workflow

1. **First Time Setup**:
   ```bash
   uv run python scripts/gmail_graph_manager.py test    # Test configuration
   uv run python scripts/gmail_graph_manager.py build   # Build initial graph
   ```

2. **Regular Usage**:
   ```bash
   uv run python scripts/gmail_graph_manager.py build   # Process new emails
   uv run python scripts/gmail_graph_manager.py debug   # Check results
   ```

3. **Maintenance**:
   ```bash
   uv run python scripts/gmail_graph_manager.py enhance # Improve descriptions
   uv run python scripts/gmail_graph_manager.py debug   # Verify improvements
   ```

## 📊 What Each Command Does

### `build`
- Fetches emails from Gmail API
- Processes emails with LLM Graph Transformer
- Stores entities and relationships in Neo4j
- Shows progress and statistics

### `debug`
- Analyzes graph structure and health
- Shows node and relationship counts
- Identifies isolated nodes
- Checks description completeness
- Provides recommendations

### `enhance`
- Finds nodes without descriptions
- Uses LLM to generate rich descriptions
- Updates nodes in Neo4j
- Shows improvement statistics

### `test`
- Tests configuration and connections
- Processes small batch of emails
- Measures performance
- Provides optimization recommendations

### `clear`
- Removes all data from Neo4j
- Confirms before deletion
- Use with caution!

## 🔧 Configuration

All settings are managed through your `.env` file. The script will validate your configuration before running.

## 🚨 Troubleshooting

If you encounter issues:

1. **Check configuration**: `uv run python scripts/gmail_graph_manager.py test`
2. **Debug the graph**: `uv run python scripts/gmail_graph_manager.py debug`
3. **Start fresh**: `uv run python scripts/gmail_graph_manager.py clear` (⚠️ deletes all data)

## 📈 Performance Tips

- Use `PARALLEL_WORKERS=3` for Anthropic, `PARALLEL_WORKERS=5` for OpenAI
- Use faster models (Claude-3-5-Haiku, GPT-3.5-turbo) for better performance
- Adjust `MAX_EMAILS_PER_BATCH` based on your needs
