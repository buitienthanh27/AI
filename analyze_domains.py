import os
import json

def analyze_domain_packs(root_dir):
    result = {}
    if not os.path.exists(root_dir):
        return result
        
    for item in os.listdir(root_dir):
        domain_path = os.path.join(root_dir, item)
        if os.path.isdir(domain_path):
            files_list = []
            for dp, _, fns in os.walk(domain_path):
                for fn in fns:
                    files_list.append(os.path.relpath(os.path.join(dp, fn), domain_path))
            result[item] = files_list
    return result

if __name__ == "__main__":
    frontend_domains = analyze_domain_packs(r"d:\AI\domain-packs")
    backend_domains = analyze_domain_packs(r"d:\AI\backend\domain_packs")
    
    with open(r"d:\AI\domain_analysis.json", "w", encoding="utf-8") as f:
        json.dump({"frontend_packs": frontend_domains, "backend_packs": backend_domains}, f, indent=2)
    print("Analyzed domain packs.")
