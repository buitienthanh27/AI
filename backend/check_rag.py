import json

try:
    with open('kb_vector_db.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    with open('rag_output.txt', 'w', encoding='utf-8') as out:
        out.write(f'Total documents: {len(data)}\n')
        latest = data[-5:] if len(data) > 5 else data
        out.write('Last 5 chunks loaded:\n')
        for doc in latest:
            meta = doc.get('metadata', {})
            text = doc.get('text', '')
            out.write(f"- Domain: {meta.get('domain_id')} | Source: {meta.get('source_name')} | Text preview: {text[:100]}...\n")
except Exception as e:
    print(f'Error reading db: {e}')
