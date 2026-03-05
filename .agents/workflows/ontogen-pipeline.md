---
description: How to automatically process documents into an OWL ontology using OntoGen MCP tools
---

# OntoGen Full Pipeline Workflow

This workflow guides you through automatically converting raw PDF or text documents into a fully structured OWL ontology using the OntoGen MCP tools. To run this, execute the following steps in order.

### Step 1: Text Extraction (Optional)
If your input files are PDFs, you first need to extract the raw text from them. For each PDF file in your dataset:
- Use the **`extract_pdf_text`** tool.
  - Provide the `pdf_path`.
  - Choose `method` ("pymupdf" is faster, "nougat" is better for academic papers but requires GPU).
  - This tool will create a `.txt` file next to the `.pdf` file.

### Step 2: Vocabulary & Terminology Extraction
Extract important terms, acronyms, relationships, and definitions from the extracted text files.
- Use the **`extract_ontology_terms`** tool for **each** text file generated in Step 1.
  - Provide `text_file` (the path to the `.txt` file).
  - Provide `model` (e.g., `gemini/gemini-2.5-flash` or `ollama/llama3`).
  - *Optional:* You can skip acronyms, relationships, or definitions by toggling the `skip_*` boolean parameters to speed this up.
  - This will output corresponding `.csv` files for terms, definitions, relationships, etc., in the same folder.

### Step 3: Category Seed Generation
Generate high-level hierarchical category seeds based on all your text files.
- Use the **`generate_ontology_categories`** tool.
  - Provide `txt_files` (a list containing all the absolute paths of the `.txt` files).
  - Provide `main_topic` (a short string describing the main topic of your dataset, e.g., "artificial intelligence").
  - Provide `generation_model`, `format_model`, and `synthesis_model` (can all be the same model, e.g., `gemini/gemini-2.5-flash`).
  - This generates robust seed files mapping the foundational ontology topics based on LLM synthesis.
  - Note the path of the generated seed file returned by the tool (usually in `/Outputs/Categories/gen_X...`).

### Step 4: Full Taxonomy Extrapolation
Expand the seed categories using the vocabulary extracted in Step 2 to build the complete taxonomy map.
- Use the **`generate_ontology_taxonomy`** tool.
  - Provide `root_dir` (the directory containing your text files and generated CSVs).
  - Provide `category_seed_file` (the absolute path to the generated seed file from Step 3).
  - Provide `txt_files` (the list of all text files again).
  - Provide `model` (e.g., `gemini/gemini-2.5-flash`).
  - This iteratively builds the ontology tree and returns a `.pkl` WordMap file, which contains the final relationships. Note the path to this `wordmap_X.pkl` file.

### Step 5: OWL Conversion
Finally, compile the taxonomy relationships and vocabulary definitions into a standard Web Ontology Language (.owl) file.
- Use the **`convert_ontogen_to_owl`** tool.
  - Provide `wmap_file` (the path to the generated `wordmap_X.pkl` file from Step 4).
  - Provide `output_file` (the desired absolute path for the final `.owl` ontology file).
  - *Optional:* Provide `definitions_file` (the path to the compiled definitions CSV if you want descriptions attached to the ontology classes).
  - This step produces the final `.owl` ontology ready for use in Protege or RDF-compatible stores!
