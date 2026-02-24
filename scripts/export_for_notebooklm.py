import os
import sys

def build_notebooklm_export():
    """
    Crawls the repository and concatenates all significant source files into
    a single output file structured for NotebookLM analysis.
    """
    # Define repository root strictly relative to this script directory
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    output_filename = os.path.join(repo_root, "notebookllm_source.txt")
    
    # Files and folders to strictly ignore
    IGNORE_DIRS = {
        '.git', '__pycache__', 'node_modules', '.venv', 'venv', 'files',
        'output', 'dist', 'build', '.pytest_cache', '.idea', '.vscode'
    }
    
    # Only capture these specific source extensions
    VALID_EXTENSIONS = {
        '.py', '.js', '.jsx', '.ts', '.tsx', 
        '.md', '.json', '.yml', '.yaml', '.css', '.html', '.sh'
    }
    
    # Specific files to ignore
    IGNORE_FILES = {
        'package-lock.json', '.DS_Store', 'notebookllm_source.txt'
    }

    print(f"Starting codebase export for NotebookLM...\nRoot: {repo_root}")
    
    processed_count = 0
    
    with open(output_filename, 'w', encoding='utf-8') as outfile:
        # Initial metadata header
        outfile.write("====== SLIDE SPEAK PROJECT CODEBASE ======\n\n")
        
        for dirpath, dirnames, filenames in os.walk(repo_root):
            # Prune ignored directories in-place so os.walk skips them
            dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
            
            for file in filenames:
                if file in IGNORE_FILES:
                    continue
                    
                ext = os.path.splitext(file)[1].lower()
                if ext not in VALID_EXTENSIONS:
                    continue
                    
                filepath = os.path.join(dirpath, file)
                rel_path = os.path.relpath(filepath, repo_root)
                
                try:
                    with open(filepath, 'r', encoding='utf-8') as infile:
                        content = infile.read()
                        
                        # Write structured header block
                        outfile.write(f"\n\n{'=' * 7} FILE: {rel_path} {'=' * 7}\n\n")
                        outfile.write(content)
                        outfile.write("\n")
                        processed_count += 1
                        print(f"Included -> {rel_path}")
                except Exception as e:
                    print(f"Skipped (Error) -> {rel_path}: {str(e)}")
                    
    print(f"\nExport complete! {processed_count} files merged.")
    print(f"Output saved to: {output_filename}")

if __name__ == "__main__":
    build_notebooklm_export()
