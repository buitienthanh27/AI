import os
import re
import json

def analyze_ts_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        imports = re.findall(r'import\s+.*?\s+from\s+[\'"](.*?)[\'"]', content)
        components = re.findall(r'(?:function|const)\s+([A-Z][a-zA-Z0-9_]*)\s*=?\s*(?:(?:function|\([^)]*\)\s*=>))', content)
        hooks = re.findall(r'\b(use[A-Z][a-zA-Z0-9_]*)\b', content)
        
        return {
            "imports": imports,
            "components": list(set(components)),
            "hooks": list(set(hooks)),
            "size": len(content)
        }
    except Exception as e:
        return {"error": str(e)}

def analyze_frontend(root_dir):
    result = {}
    for dirpath, _, filenames in os.walk(root_dir):
        if 'node_modules' in dirpath or '.next' in dirpath:
            continue
        for filename in filenames:
            if filename.endswith('.tsx') or filename.endswith('.ts'):
                filepath = os.path.join(dirpath, filename)
                rel_path = os.path.relpath(filepath, root_dir)
                result[rel_path] = analyze_ts_file(filepath)
    return result

if __name__ == "__main__":
    frontend_data = analyze_frontend(r"d:\AI\frontend")
    with open(r"d:\AI\frontend_analysis.json", "w", encoding="utf-8") as f:
        json.dump(frontend_data, f, indent=2)
    print(f"Analyzed {len(frontend_data)} TS/TSX files in frontend.")
