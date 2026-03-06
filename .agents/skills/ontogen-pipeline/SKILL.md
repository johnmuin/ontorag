---
name: ontogen-pipeline
description: Run the OntoGen document-to-ontology pipeline in this repository. Use when Codex needs to turn local PDFs or text files into extracted terms, definitions, relationships, category seed files, taxonomy artifacts, or final OWL ontologies with `src/OntoGen`, its MCP server, or the equivalent CLI scripts.
---

# OntoGen Pipeline

Assume the current workspace is this repository. Prefer the OntoGen MCP tools when they are already available in the session; otherwise run the local scripts in `src/OntoGen/` from the repository root.

## Workflow

1. Inspect the input set and identify the current stage.
   - Reuse existing `.processed.*.txt`, `.terms.csv`, `.definitions.csv`, `.relationships.csv`, `*_categories_seed.*.txt`, or `wordmap_*.pkl` artifacts instead of regenerating them.
   - Read `./references/pipeline.md` when you need the artifact map, command templates, or environment gotchas.

2. Extract or reuse text.
   - For PDFs, prefer `pymupdf` when speed and fewer dependencies matter.
   - Use `nougat` only when paper layout fidelity matters and the runtime is already configured for it.
   - Do not assume the MCP server is configured just because `src/OntoGen/mcp_server.py` exists.

3. Optionally narrow the corpus to `abstract` and `introduction`.
   - Prefer this for scientific papers when the user wants cleaner ontology seeds or faster runs.
   - Skip this reduction for short plain-text corpora or when full-document recall matters more than precision.

4. Extract terminology for each selected text file.
   - Produce terms first; include acronyms, definitions, and relationships unless the user explicitly wants a faster or cheaper pass.
   - Confirm the expected CSV sidecars were written before moving to category generation.

5. Generate category seeds across the selected text files.
   - Use a concise `main_topic`.
   - Prefer using one provider family across generation, formatting, and synthesis unless the user has a reason to split models.

6. Generate the taxonomy from the selected seed file and extracted vocabulary.
   - Keep the root directory aligned with the folder containing the generated CSV sidecars.
   - Surface the resulting `wordmap_*.pkl` path explicitly.

7. Convert the taxonomy to OWL when the user wants a portable ontology artifact.
   - Pass definitions when available so the OWL classes retain descriptions.
   - Surface the final `.owl` path explicitly.

8. Report outputs and blockers.
   - Return concrete artifact paths, which stage produced them, and what is missing if the pipeline stopped early.
   - If a step fails because dependencies or model access are missing, stop and name the exact prerequisite instead of guessing.

## Execution Modes

### MCP First

Use the OntoGen MCP tools when the session already exposes:

- `extract_pdf_text`
- `extract_document_sections`
- `extract_ontology_terms`
- `generate_ontology_categories`
- `generate_ontology_taxonomy`
- `convert_ontogen_to_owl`

### CLI Fallback

Run the repository-local scripts when MCP tools are unavailable. Use repository-root-relative paths such as:

- `python src/OntoGen/extract_plain_text.py ...`
- `python src/OntoGen/extract_sections.py ...`
- `python src/OntoGen/run_termo.py ...`
- `python src/OntoGen/generate_categories.py ...`
- `python src/OntoGen/generate_taxonomy.py ...`

## References

- Read `./references/pipeline.md` for command templates, artifact naming, and decision rules.
- Read `src/OntoGen/README.md` for the original pipeline examples.
- Read `src/OntoGen/README_MCP.md` when you need MCP-specific setup or supported tool names.
