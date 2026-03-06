import os
import sys
import glob
from pathlib import Path

# Fix the import path so Python can find the source files
ontogen_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "src", "OntoGen"))
sys.path.insert(0, ontogen_path)
sys.path.insert(0, os.path.join(ontogen_path, "termo"))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src", "OntoRAG", "utils")))

from run_termo import extract_terms
from generate_categories import generate_categories
from generate_taxonomy import generate_taxonomy
from ontogen2owl import OntoGen2Owl

def main():
    # 🌟 CONFIGURATION
    # Replace this with the absolute path to your folder containing the 100+ KGM PDF/TXT files
    DATA_DIR = "/Users/dreamingxu/prome/Projects/KGM/md_output_1101/" 
    
    # Model Configuration
    # You can change these to Gemini or Deepseek or Ollama depending on your MCP setup
    MODEL_TERMS = "gemini/gemini-3.1-flash-lite-preview"
    MODEL_GEN = "gemini/gemini-3.1-flash-lite-preview"
    
    MAIN_TOPIC = "Konjac Glucomannan (KGM)"
    
    print(f"Starting Batch Pipeline for directory: {DATA_DIR}")
    if not os.path.exists(DATA_DIR):
        print("Please edit the DATA_DIR path in this script before running.")
        return

    # Find all text files (assuming PDF extraction to .txt is already done, 
    # if you only have PDFs, you need to run process_pdf on them first)
    txt_files = glob.glob(os.path.join(DATA_DIR, "*.txt")) + glob.glob(os.path.join(DATA_DIR, "*.md"))
    
    if len(txt_files) == 0:
        print("No text files found. Make sure to extract your PDFs to .txt first.")
        return
        
    print(f"Found {len(txt_files)} documents to process.")

    # ---------------------------------------------------------
    # STEP 1: Extract Terms (Iterate through all documents)
    # ---------------------------------------------------------
    print("\n--- STEP 1: Extracting Vocabulary & Terminology ---")
    for i, txt_file in enumerate(txt_files):
        stem = Path(txt_file).stem
        parent = Path(txt_file).parent
        term_file = parent / (stem + ".terms.csv")
        rela_file = parent / (stem + ".relationships.csv")
        
        # Resume ability: skip if files already exist
        if term_file.exists() and rela_file.exists():
            print(f"Skipping ({i+1}/{len(txt_files)}): {os.path.basename(txt_file)} (Already extracted)")
            continue
            
        print(f"Processing ({i+1}/{len(txt_files)}): {os.path.basename(txt_file)}")
        # This generates .terms.csv, .acronyms.csv, etc. in the same folder
        extract_terms(
            txt_file,
            model=MODEL_TERMS,
            max_length_split_terms=2000,
            max_length_split_acronyms=2000,
            max_length_split_definitions=2000,
            max_length_split_relationships=2000
        )

    # ---------------------------------------------------------
    # STEP 2: Generate Initial Seed Categories
    # ---------------------------------------------------------
    print("\n--- STEP 2: Generating Initial Category Seeds ---")
    generate_categories(
        txt_files=txt_files,
        main_topic=MAIN_TOPIC,
        generation_model=MODEL_GEN,
        format_model=MODEL_GEN,
        synthesis_model=MODEL_GEN,
        num_retries_consistency=2, # Keep small to save API costs
        num_generated_seed=1       # Generate 1 robust seed
    )
    
    # The output is saved in the auto-created 'categories' folder.
    # We grab the first seed file generated for the next step.
    seed_files = glob.glob("categories/*_categories_seed.0.txt")
    if not seed_files:
        print("Failed to generate category seeds.")
        return
    seed_file_path = os.path.abspath(seed_files[0])
    print(f"Category Seed generated at: {seed_file_path}")

    # ---------------------------------------------------------
    # STEP 3: Generate Final Taxonomy (Iterative Updating)
    # ---------------------------------------------------------
    print("\n--- STEP 3: Generating Iterative Taxonomy ---")
    # This step EXACTLY implements the paper's logic: 
    # It takes the initial categories, and iterates document-by-document
    # to classify new terms and relationships into the tree schema.
    generate_taxonomy(
        root_dir=DATA_DIR,
        category_seed_file=seed_file_path,
        txt_files=txt_files,
        model=MODEL_GEN,
        model_params={},
        num_iterations=1,
        prompt_include_path=True,
        backend="litellm"
    )
    
    # The outputs are saved in 'taxonomy_scX_Y'
    wmap_files = glob.glob("taxonomy_*/wordmap_0.pkl")
    if not wmap_files:
        print("Failed to generate taxonomy wordmap.")
        return
    wmap_file_path = os.path.abspath(wmap_files[0])
    print(f"Final Taxonomy mapped at: {wmap_file_path}")

    # ---------------------------------------------------------
    # STEP 4: Convert to OWL Ontology
    # ---------------------------------------------------------
    print("\n--- STEP 4: Assembling OWL File ---")
    output_owl_path = os.path.join(DATA_DIR, f"{MAIN_TOPIC.replace(' ', '_')}.owl")
    converter = OntoGen2Owl()
    converter(
        wmap=wmap_file_path,
        definitions=None, # You can manually point this to a merged definitions CSV
        output_file=output_owl_path
    )
    
    print("\n============== SUCCESS ==============")
    print(f"KGM Ontology successfully generated at: {output_owl_path}")

if __name__ == "__main__":
    main()
