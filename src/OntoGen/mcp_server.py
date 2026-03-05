import os
import sys
from pathlib import Path
from typing import List, Optional

from mcp.server.fastmcp import FastMCP

# Ensure the submodules are accessible
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

import extract_plain_text
import extract_sections
from run_termo import extract_terms as termo_extract_terms
from generate_categories import generate_categories as gen_categories
from generate_taxonomy import generate_taxonomy as gen_taxonomy

# OntoGen2Owl is in a different directory structure (src/OntoRAG/utils)
ontorag_utils_dir = os.path.join(os.path.dirname(current_dir), "OntoRAG", "utils")
if ontorag_utils_dir not in sys.path:
    sys.path.append(ontorag_utils_dir)
from ontogen2owl import OntoGen2Owl

mcp = FastMCP("OntoGen MCP Server")

@mcp.tool()
def extract_pdf_text(pdf_path: str, method: str = "pymupdf", threshold_num_repetitions: int = 5) -> str:
    """
    Extract text from a PDF file using PyMuPDF or Nougat.
    
    Args:
        pdf_path: Absolute path to the PDF file.
        method: "pymupdf" or "nougat" (nougat requires GPU/extra dependencies).
        threshold_num_repetitions: Threshold number of repetitions to remove repeated lines.
    """
    if not os.path.exists(pdf_path):
        return f"Error: PDF path '{pdf_path}' does not exist."
    
    try:
        # We use process_pdf from extract_plain_text
        output_txt = extract_plain_text.process_pdf(
            pdf_path, 
            threshold_num_repetitions=threshold_num_repetitions,
            # For simplicity we default to pymupdf here if nougat needs model downloading
            model=None if method == "pymupdf" else "0.1.0-small"
        )
        return f"Extraction completed. Saved to adjacent txt file."
    except Exception as e:
        return f"Error extracting PDF text: {str(e)}"


@mcp.tool()
def extract_document_sections(file_path: str, section: str = "abstract", method: str = "pymupdf") -> str:
    """
    Extract specific document sections (like Abstract and Introduction) from text or PDF.
    
    Args:
        file_path: Absolute path to the input file (txt or pdftxt/markdown).
        section: "abstract" or "introduction"
        method: "pymupdf" or "nougat" depending on how the document was generated.
    """
    if not os.path.exists(file_path):
        return f"Error: File path '{file_path}' does not exist."
        
    try:
        if section.lower() == "abstract":
            if method == "pymupdf":
                result = extract_sections.extract_abstract_pymupdf(file_path)
            else:
                result = extract_sections.extract_abstract_nougat(file_path)
        elif section.lower() == "introduction":
            if method == "pymupdf":
                result = extract_sections.extract_introduction_pymupdf(file_path)
            else:
                result = extract_sections.extract_introduction_nougat(file_path)
        else:
            return "Error: section must be 'abstract' or 'introduction'"
            
        if result:
            return f"Extracted {section}:\n\n{result}"
        else:
            return f"Could not extract {section} from {file_path} using method {method}."
    except Exception as e:
        return f"Error extracting sections: {str(e)}"


@mcp.tool()
def extract_ontology_terms(
    text_file: str, 
    model: str, 
    api_key: Optional[str] = None,
    api_base: Optional[str] = None,
    max_length_split_terms: int = 2000,
    skip_acronyms: bool = False,
    skip_definitions: bool = False,
    skip_relationships: bool = False
) -> str:
    """
    Extract terms, acronyms, definitions, and relationships into CSVs.
    
    Args:
        text_file: Absolute path to the text file to process.
        model: LLM identifier (e.g., 'gemini/gemini-2.5-flash', 'ollama/llama3', 'deepseek/deepseek-chat').
        api_key: Optional API key for Gemini/OpenAI/Anthropic/DeepSeek providers.
        api_base: Optional base URL for API endpoint.
        max_length_split_terms: Chunk size for extraction.
        skip_acronyms: Skip acronym extraction.
        skip_definitions: Skip definition extraction.
        skip_relationships: Skip relationship extraction.
    """
    if not os.path.exists(text_file):
        return f"Error: Text file '{text_file}' does not exist."
        
    if api_key:
        # Standardize for litellm
        if model.startswith("gemini/"):
            os.environ["GEMINI_API_KEY"] = api_key
        elif model.startswith("openai/"):
            os.environ["OPENAI_API_KEY"] = api_key
        elif model.startswith("deepseek/"):
            os.environ["DEEPSEEK_API_KEY"] = api_key
        elif model.startswith("anthropic/"):
            os.environ["ANTHROPIC_API_KEY"] = api_key
            
    try:
        model_params = {}
        if api_base:
            model_params["api_base"] = api_base
            
        termo_extract_terms(
            text_file,
            model=model,
            max_length_split_terms=max_length_split_terms,
            max_length_split_acronyms=max_length_split_terms,
            max_length_split_definitions=max_length_split_terms,
            max_length_split_relationships=max_length_split_terms,
            model_params=model_params,
            skip_acronyms=skip_acronyms,
            skip_definitions=skip_definitions,
            skip_relationships=skip_relationships
        )
        return "Terms extraction completed successfully."
    except Exception as e:
        return f"Error extracting terminology: {str(e)}"


@mcp.tool()
def generate_ontology_categories(
    txt_files: List[str],
    main_topic: str,
    generation_model: str,
    format_model: str,
    synthesis_model: str,
    api_key: Optional[str] = None,
    api_base: Optional[str] = None,
    num_retries: int = 2,
    num_generated_seed: int = 2
) -> str:
    """
    Generate hierarchical category seeds for a given topic from text chunks.
    
    Args:
        txt_files: List of absolute paths to the text files to process.
        main_topic: Topic representing the dataset.
        generation_model: LLM for generation (e.g. gemini/gemini-2.5-flash)
        format_model: LLM for format correction.
        synthesis_model: LLM for synthesis.
        api_key: Optional provider API key.
        api_base: Optional API base.
        num_retries: Retries for consistency.
        num_generated_seed: Number of seeds to generate.
    """
    if api_key:
        if generation_model.startswith("gemini/"):
            os.environ["GEMINI_API_KEY"] = api_key
        elif generation_model.startswith("deepseek/"):
            os.environ["DEEPSEEK_API_KEY"] = api_key
            
    try:
        options = {}
        if api_base:
            options["api_base"] = api_base
            
        gen_categories(
            txt_files=txt_files,
            main_topic=main_topic,
            generation_model=generation_model,
            format_model=format_model,
            synthesis_model=synthesis_model,
            num_retries_consistency=num_retries,
            num_generated_seed=num_generated_seed,
            generation_model_options=options,
            format_model_options=options,
            synthesis_model_options=options
        )
        return "Categories generated successfully into the 'categories' directory."
    except Exception as e:
        return f"Error generating categories: {str(e)}"


@mcp.tool()
def generate_ontology_taxonomy(
    root_dir: str,
    category_seed_file: str,
    txt_files: List[str],
    model: str,
    api_key: Optional[str] = None,
    api_base: Optional[str] = None,
    num_iterations: int = 1,
    prompt_include_path: bool = True
) -> str:
    """
    Generate a complete taxonomy from texts and seed categories.
    
    Args:
        root_dir: Root directory containing extracted terms/acronyms CSVs.
        category_seed_file: The selected generated categories seed file.
        txt_files: List of text files.
        model: LLM model.
        api_key: Optional provider API key.
        api_base: Optional API base.
        num_iterations: Number of iterations.
        prompt_include_path: Bias inference with existing taxonomy depth.
    """
    if api_key:
        if model.startswith("gemini/"):
            os.environ["GEMINI_API_KEY"] = api_key
        elif model.startswith("deepseek/"):
            os.environ["DEEPSEEK_API_KEY"] = api_key
            
    try:
        options = {}
        if api_base:
            options["api_base"] = api_base
            
        gen_taxonomy(
            root_dir=root_dir,
            category_seed_file=category_seed_file,
            txt_files=txt_files,
            model=model,
            model_params=options,
            num_iterations=num_iterations,
            prompt_include_path=prompt_include_path,
            backend="litellm", # now obsolete, but kept for signature matching
        )
        return "Taxonomy generation completed. Check 'taxonomy_scX_Y' outputs."
    except Exception as e:
        return f"Error generating taxonomy: {str(e)}"


@mcp.tool()
def convert_ontogen_to_owl(
    wmap_file: str,
    output_file: str,
    definitions_file: Optional[str] = None
) -> str:
    """
    Convert extracted relationships and definitions into an OWL ontology.
    
    Args:
        wmap_file: The wordmap_X.pkl pickle file generated.
        output_file: Output absolute path for the .owl file.
        definitions_file: Optional definitions CSV file.
    """
    if not os.path.exists(wmap_file):
        return f"Error: Wordmap file '{wmap_file}' does not exist."
        
    if definitions_file and not os.path.exists(definitions_file):
        return f"Error: Definitions file '{definitions_file}' does not exist."
        
    try:
        transf = OntoGen2Owl()
        transf(
            wmap=wmap_file,
            definitions=definitions_file,
            output_file=output_file
        )
        return f"Successfully generated OWL Ontology at {output_file}"
    except Exception as e:
        return f"Error converting to OWL: {str(e)}"

if __name__ == "__main__":
    mcp.run()
