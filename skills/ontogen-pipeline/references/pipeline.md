# OntoGen Pipeline Reference

## Preconditions

- Run from the repository root when using the CLI fallback.
- Ensure the active environment includes `src/OntoGen/requirements.txt`.
- Ensure model access exists for the chosen provider string:
  - `ollama/<model>` for local Ollama
  - `openai/...`, `gemini/...`, `deepseek/...`, or `anthropic/...` with matching API keys
- Install the required spaCy models when terminology extraction depends on them:
  - `en_core_web_sm`
  - `en_core_web_trf`

## Artifact Map

- `paper.pdf`
  - `paper.raw.nougat.txt`
  - `paper.processed.nougat.txt`
  - `paper.raw.pymupdf.txt`
  - `paper.processed.pymupdf.txt`
  - `paper.doi.txt` when DOI extraction succeeds
- `paper.processed.<method>.txt`
  - `paper.processed.<method>.abstract.txt`
  - `paper.processed.<method>.introduction.txt`
- `<doc>.txt`
  - `<doc>.terms.csv`
  - `<doc>.acronyms.csv`
  - `<doc>.definitions.csv`
  - `<doc>.relationships.csv`
- Category generation writes `categories/<main_topic>_categories_seed.<n>.txt`
- Taxonomy generation writes `taxonomy_sc<retry>_<seed>/wordmap_<iteration>.pkl` and `tree_<iteration>.pkl`
- OWL conversion writes the requested output `.owl`

## Decision Rules

- Reuse existing artifacts instead of regenerating them whenever possible.
- Prefer `pymupdf` for fast local extraction.
- Prefer `abstract` and `introduction` slices for scientific papers when the user wants cleaner concept extraction or faster runs.
- Keep all taxonomy input `.txt` files in the same directory; the CLI wrapper expects one shared sidecar directory.

## MCP vs CLI

- Prefer MCP tools when they are already available in the session.
- Use the CLI fallback from the repository root when MCP is unavailable:

```bash
python src/OntoGen/extract_plain_text.py --recompute --no-skipping --model '0.1.0-base' --batchsize 10 /abs/path/paper.pdf
python src/OntoGen/extract_sections.py --pymupdf --abstract --introduction /abs/path/paper.processed.pymupdf.txt
python src/OntoGen/run_termo.py ollama/llama3 /abs/path/paper.processed.pymupdf.abstract.txt --temperature 0.7 --num_ctx 8000
python src/OntoGen/generate_categories.py 'Main Topic' /abs/path/paper.processed.pymupdf.abstract.txt /abs/path/paper.processed.pymupdf.introduction.txt --generation-model ollama/llama3 --format-model ollama/llama3 --synthesis-model ollama/llama3 --num-retries 3 --num-generated-seed 5
python src/OntoGen/generate_taxonomy.py /abs/path/to/categories/Main\ Topic_categories_seed.0.txt /abs/path/paper.processed.pymupdf.abstract.txt /abs/path/paper.processed.pymupdf.introduction.txt --model ollama/llama3 --num_ctx 16000 --temperature 0.1 --num-iterations 5 --prompt-include-path
```

## Known Gotchas

- `extract_pdf_text` in `src/OntoGen/mcp_server.py` still routes through `process_pdf`, and `process_pdf` invokes `nougat` before PyMuPDF. If the environment lacks the `nougat` command, start from an existing text file or add a dedicated PyMuPDF-only extraction step.
- `generate_ontology_categories` and `generate_ontology_taxonomy` return generic success messages in MCP mode. Inspect `categories/` and `taxonomy_sc*_*` directly to find the output files.
- `generate_taxonomy.py` reads `<stem>.terms.csv` and `<stem>.acronyms.csv` from the shared `root_dir`, so mixed input directories are not supported without normalization.
