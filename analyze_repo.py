import os
import ast
import json

def analyze_python_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        tree = ast.parse(content)
        
        imports = []
        classes = []
        functions = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module if node.module else ''
                for alias in node.names:
                    imports.append(f"{module}.{alias.name}")
            elif isinstance(node, ast.ClassDef):
                classes.append(node.name)
            elif isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
                functions.append(node.name)
                
        return {
            "imports": imports,
            "classes": classes,
            "functions": functions,
            "size": len(content)
        }
    except Exception as e:
        return {"error": str(e)}

def analyze_backend(root_dir):
    result = {}
    for dirpath, _, filenames in os.walk(root_dir):
        if '__pycache__' in dirpath or '.venv' in dirpath or '.chroma_db' in dirpath:
            continue
        for filename in filenames:
            if filename.endswith('.py'):
                filepath = os.path.join(dirpath, filename)
                rel_path = os.path.relpath(filepath, root_dir)
                result[rel_path] = analyze_python_file(filepath)
    return result

if __name__ == "__main__":
    backend_data = analyze_backend(r"d:\AI\backend")
    with open(r"d:\AI\backend_analysis.json", "w", encoding="utf-8") as f:
        json.dump(backend_data, f, indent=2)
    print(f"Analyzed {len(backend_data)} Python files in backend.")
