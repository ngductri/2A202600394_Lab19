# query_engine.py
from utils import print_step

def graph_rag_query(model, model_name, G, query):
    print_step(f"PHASE 5 - QUERYING ({model_name}): '{query}'")
    
    # 1. Extract entity from query
    print("[1/4] Extracting main entity from query...")
    extract_prompt = f"Identify the primary entity (company, person) in this question. Return ONLY the name: '{query}'"
    response = model.generate_content(extract_prompt)
    entity = response.text.strip().strip('"').strip("'").title()
    print(f"    - Detected entity: {entity}")
    
    # 2. Traverse graph 2-hop
    print(f"[2/4] Traversing graph (2-hop) for '{entity}'...")
    if entity not in G:
        print(f"    - Exact match for '{entity}' not found. Searching fuzzy...")
        nodes = list(G.nodes())
        matches = [n for n in nodes if entity.lower() in n.lower() or n.lower() in entity.lower()]
        if matches:
            entity = matches[0]
            print(f"    - Fuzzy match used: {entity}")
        else:
            return "Dữ liệu không chứa thông tin về thực thể này."

    # BFS to get neighbors up to 2 hops
    subgraph_nodes = {entity}
    for n1 in G.neighbors(entity):
        subgraph_nodes.add(n1)
        for n2 in G.neighbors(n1):
            subgraph_nodes.add(n2)
    
    subgraph = G.subgraph(subgraph_nodes)
    
    # 3. Textualization
    print("[3/4] Textualizing subgraph context...")
    context_lines = []
    for u, v, data in subgraph.edges(data=True):
        context_lines.append(f"- {u} has relationship {data['relation']} with {v}")
    
    context_text = "\n".join(context_lines)
    
    # 4. Final LLM Answer
    print(f"[4/4] Generating final answer with {model_name}...")
    final_prompt = f"""
    Dựa trên các mối quan hệ dưới đây, hãy trả lời câu hỏi của người dùng.
    
    Ngữ cảnh:
    {context_text}
    
    Câu hỏi: {query}
    Trả lời ngắn gọn, tiếng Việt, và chính xác.
    """
    
    response = model.generate_content(final_prompt)
    return response.text
