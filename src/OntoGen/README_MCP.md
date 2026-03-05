# OntoGen MCP Server

This repository provides a fully integrated Model Context Protocol (MCP) server for `OntoGen`. 
Through this MCP interface, LLMs and other consumers can easily extract terms, categories, taxonomies, and OWL ontologies from technical documents without needing to interact manually with the CLI scripts.

## Installation

Before running the MCP server, ensure you have installed the updated dependencies:

```bash
uv pip install -r src/OntoGen/requirements.txt
```

### Spacy English Model Requirement
The ontology generation tools use `spacy`, which requires pre-trained models. The categorization tool depends on `en_core_web_sm`, while the terminology extraction tool (`termo.py`) depends on the Transformer-based `en_core_web_trf` model. 

Since `uv` virtual environments might not have `pip` available to run the standard `python -m spacy download` command, you should install the model wheels directly:
```bash
uv pip install "https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"
uv pip install "https://github.com/explosion/spacy-models/releases/download/en_core_web_trf-3.8.0/en_core_web_trf-3.8.0-py3-none-any.whl"
```
*(If you need to install it offline, you can download the `.whl` files from your browser and replace the URLs with your local file paths).*

## Connecting to Claude Desktop

To add the OntoGen MCP server to your Claude Desktop application, edit your `claude_desktop_config.json` (typically located at `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS) and add the following entry:

```json
{
  "mcpServers": {
    "ontogen": {
      "command": "uv",
      "args": [
        "run",
        "--project", "/absolute/path/to/OntoGen",
        "/absolute/path/to/OntoGen/src/OntoGen/mcp_server.py"
      ],
      "env": {
        "PYTHONPATH": "/absolute/path/to/OntoGen/src",
        "GEMINI_API_KEY": "your-gemini-key",
        "DEEPSEEK_API_KEY": "your-deepseek-key",
        "OPENAI_API_KEY": "your-openai-key"
      }
    }
  }
}
```

Make sure to replace `/absolute/path/to/OntoGen` with the actual path to this repository on your system (e.g. `/Users/dreamingxu/apps/ontorag`).

> **Alternative**: If you want to use the virtual environment executable directly instead of `uv run`, set `command` to `/absolute/path/to/OntoGen/.venv/bin/python` and `args` to `["/absolute/path/to/OntoGen/src/OntoGen/mcp_server.py"]`.

## Exposed Tools
- `extract_pdf_text`: Extracts text from a PDF file using PyMuPDF or Nougat.
- `extract_document_sections`: Extracts specific document sections (like Abstract and Introduction) from text.
- `extract_ontology_terms`: Extracts terms, acronyms, definitions, and relationships into CSVs.
- `generate_ontology_categories`: Generates hierarchical category seeds for a given topic from text chunks.
- `generate_ontology_taxonomy`: Generates a complete taxonomy from texts and seed categories.
- `convert_ontogen_to_owl`: Converts generated relationships and definitions into a usable OWL ontology file.

## Provider Support
Thanks to `litellm`, the LLM-dependent tools now accept a wide range of models. Remember to prefix the model string when passing arguments:
- **Gemini**: `gemini/gemini-2.5-flash`
- **DeepSeek**: `deepseek/deepseek-chat`
- **Ollama**: `ollama/llama3`
- **OpenAI**: `openai/gpt-4o`
