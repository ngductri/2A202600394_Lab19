# visualize_graph.py
import json
import os
from collections import defaultdict
from pyvis.network import Network
import networkx as nx
import config
from graph_manager import build_graph
from utils import print_step

# 10 công ty chính
COMPANY_KEYWORDS = {
    "OpenAI": ["Openai", "Gpt", "Chatgpt", "Dall-E", "Whisper", "Sora", "Sam Altman"],
    "DeepMind": ["Deepmind", "Google Deepmind", "Alphago", "Alphafold", "Alphazero", "Demis Hassabis", "Gemini"],
    "Microsoft": ["Microsoft", "Azure", "Copilot", "Satya Nadella", "Bing", "Maia", "Phi-3"],
    "Anthropic": ["Anthropic", "Claude", "Dario Amodei", "Daniela Amodei", "Constitutional Ai"],
    "Meta AI": ["Meta", "Facebook", "Llama", "Fair", "Yann Lecun", "Mark Zuckerberg", "Pytorch", "Instagram", "Whatsapp", "Ray-Ban"],
    "Nvidia": ["Nvidia", "Cuda", "H100", "A100", "Jensen Huang", "Blackwell", "Hopper"],
    "Tesla AI": ["Tesla", "Fsd", "Dojo", "Optimus", "Tesla Bot"],
    "xAI": ["Xai", "Grok", "Colossus"],
    "Mistral AI": ["Mistral", "Mixtral", "Arthur Mensch"],
    "Cohere": ["Cohere", "Command", "Aidan Gomez"],
}

COMPANY_COLORS = {
    "OpenAI": "#FF6B6B",
    "DeepMind": "#4ECDC4",
    "Microsoft": "#45B7D1",
    "Anthropic": "#96CEB4",
    "Meta AI": "#1877F2",
    "Nvidia": "#76B900",
    "Tesla AI": "#E82127",
    "xAI": "#A855F7",
    "Mistral AI": "#FF9F43",
    "Cohere": "#00B894",
    "Other": "#78909C",
}

def classify_node(node_name):
    for company, keywords in COMPANY_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in node_name.lower():
                return company
    return "Other"


def visualize_interactive(G, output_path="knowledge_graph.html", show_all=False):
    """Tạo đồ thị tương tác bằng Pyvis, mở trên trình duyệt"""
    print_step("INTERACTIVE KNOWLEDGE GRAPH (PYVIS)")
    
    degrees = dict(G.degree())
    
    # Lọc node: chỉ giữ node có degree >= 2 (trừ khi show_all=True)
    if not show_all:
        keep = [n for n in G.nodes() if degrees.get(n, 0) >= 2]
        G_vis = G.subgraph(keep).copy()
        print(f"[1/3] Filtered: {G_vis.number_of_nodes()} nodes, {G_vis.number_of_edges()} edges "
              f"(from {G.number_of_nodes()} / {G.number_of_edges()})")
    else:
        G_vis = G
        print(f"[1/3] Full graph: {G_vis.number_of_nodes()} nodes, {G_vis.number_of_edges()} edges")
    
    # Tạo Pyvis network
    print("[2/3] Building interactive network...")
    net = Network(
        height="900px",
        width="100%",
        bgcolor="#0f0f23",
        font_color="white",
        directed=True,
        select_menu=True,
        filter_menu=True
    )
    
    # Cấu hình physics cho layout đẹp
    net.set_options("""
    {
      "physics": {
        "forceAtlas2Based": {
          "gravitationalConstant": -80,
          "centralGravity": 0.008,
          "springLength": 180,
          "springConstant": 0.02,
          "damping": 0.5,
          "avoidOverlap": 0.8
        },
        "solver": "forceAtlas2Based",
        "stabilization": {
          "enabled": true,
          "iterations": 200
        }
      },
      "nodes": {
        "borderWidth": 2,
        "borderWidthSelected": 4,
        "font": {
          "size": 14,
          "face": "Arial",
          "strokeWidth": 3,
          "strokeColor": "#000000"
        }
      },
      "edges": {
        "color": {
          "inherit": false,
          "color": "#ffffff",
          "opacity": 0.3
        },
        "arrows": {
          "to": {
            "enabled": true,
            "scaleFactor": 0.5
          }
        },
        "smooth": {
          "type": "curvedCW",
          "roundness": 0.15
        },
        "font": {
          "size": 10,
          "color": "#FFD700",
          "strokeWidth": 0,
          "align": "middle"
        }
      },
      "interaction": {
        "hover": true,
        "tooltipDelay": 100,
        "navigationButtons": true
      }
    }
    """)
    
    # Thêm nodes
    degrees_vis = dict(G_vis.degree())
    node_groups = defaultdict(int)
    
    for node in G_vis.nodes():
        group = classify_node(node)
        color = COMPANY_COLORS.get(group, COMPANY_COLORS["Other"])
        deg = degrees_vis.get(node, 1)
        size = max(deg * 8, 15)  # Scale size theo degree
        
        node_groups[group] += 1
        
        # Tooltip hiển thị khi hover
        tooltip = f"<b>{node}</b><br>Group: {group}<br>Connections: {deg}"
        
        net.add_node(
            node,
            label=node,
            title=tooltip,
            color=color,
            size=size,
            group=group,
            font={"size": max(10, min(deg * 3, 22))}
        )
    
    # Thêm edges
    for u, v, data in G_vis.edges(data=True):
        relation = data.get('relation', '')
        net.add_edge(u, v, title=relation, label=relation)
    
    # Log thống kê
    for group, count in sorted(node_groups.items(), key=lambda x: x[1], reverse=True):
        print(f"    - {group}: {count} nodes")
    
    # Xuất HTML
    print(f"[3/3] Saving interactive graph to: {output_path}")
    net.save_graph(output_path)
    
    # Thêm legend vào HTML
    _inject_legend(output_path, node_groups)
    
    print(f"\n>>> Mở file '{output_path}' trong trình duyệt để xem đồ thị tương tác!")
    print("    - Kéo thả node để di chuyển")
    print("    - Scroll để zoom in/out")
    print("    - Hover để xem thông tin chi tiết")
    print("    - Click node để highlight connections")


def _inject_legend(html_path, node_groups):
    """Thêm legend HTML vào file đồ thị"""
    legend_items = ""
    for name, color in COMPANY_COLORS.items():
        count = node_groups.get(name, 0)
        if count > 0:
            legend_items += f"""
            <div style="display:flex;align-items:center;margin:4px 0;">
                <div style="width:14px;height:14px;border-radius:50%;background:{color};margin-right:8px;flex-shrink:0;"></div>
                <span>{name} ({count})</span>
            </div>"""
    
    legend_html = f"""
    <div id="graph-legend" style="
        position:fixed;top:10px;left:10px;z-index:9999;
        background:rgba(22,33,62,0.95);color:white;padding:15px 20px;
        border-radius:10px;font-family:Arial;font-size:13px;
        border:1px solid #444;box-shadow:0 4px 15px rgba(0,0,0,0.5);
        max-height:400px;overflow-y:auto;">
        <div style="font-weight:bold;font-size:15px;margin-bottom:10px;color:#FFD700;">
            📊 Company Clusters
        </div>
        {legend_items}
    </div>
    """
    
    try:
        with open(html_path, "r", encoding="utf-8") as f:
            content = f.read()
    except UnicodeDecodeError:
        with open(html_path, "r", encoding="latin-1") as f:
            content = f.read()
    
    content = content.replace("</body>", legend_html + "\n</body>")
    
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)


def visualize_subgraph_interactive(G, center_entity, hops=2, output_path="subgraph.html"):
    """Vẽ subgraph tương tác quanh một thực thể"""
    print_step(f"INTERACTIVE SUBGRAPH: '{center_entity}' ({hops}-hop)")
    
    target = None
    for node in G.nodes():
        if center_entity.lower() in node.lower():
            target = node
            break
    if not target:
        print(f"Entity '{center_entity}' not found.")
        return
    
    # BFS
    sub_nodes = {target}
    frontier = {target}
    for _ in range(hops):
        next_frontier = set()
        for n in frontier:
            for nb in G.neighbors(n):
                next_frontier.add(nb)
                sub_nodes.add(nb)
            for pr in G.predecessors(n):
                next_frontier.add(pr)
                sub_nodes.add(pr)
        frontier = next_frontier
    
    subgraph = G.subgraph(sub_nodes)
    
    net = Network(height="800px", width="100%", bgcolor="#0f0f23", font_color="white", directed=True)
    
    net.set_options("""
    {
      "physics": {
        "forceAtlas2Based": {
          "gravitationalConstant": -60,
          "springLength": 150,
          "springConstant": 0.03,
          "avoidOverlap": 0.9
        },
        "solver": "forceAtlas2Based",
        "stabilization": {"enabled": true, "iterations": 150}
      },
      "interaction": {"hover": true, "navigationButtons": true}
    }
    """)
    
    for node in subgraph.nodes():
        group = classify_node(node)
        color = "#FFD700" if node == target else COMPANY_COLORS.get(group, COMPANY_COLORS["Other"])
        size = 40 if node == target else 20
        font_size = 18 if node == target else 13
        
        net.add_node(node, label=node, title=f"<b>{node}</b><br>Group: {group}", 
                     color=color, size=size, font={"size": font_size})
    
    for u, v, data in subgraph.edges(data=True):
        relation = data.get('relation', '')
        net.add_edge(u, v, title=relation, label=relation)
    
    net.save_graph(output_path)
    print(f"Saved: {output_path}")
    print(f">>> Mở '{output_path}' trong trình duyệt để xem!")


if __name__ == "__main__":
    if not os.path.exists(config.TRIPLES_FILE):
        print(f"File {config.TRIPLES_FILE} not found. Run main.py first.")
        exit()
    
    with open(config.TRIPLES_FILE, "r", encoding="utf-8") as f:
        all_triples = json.load(f)
    
    G = build_graph(all_triples)
    
    # 1. Đồ thị tổng quan (tương tác)
    visualize_interactive(G, output_path="knowledge_graph.html")
    
    # 2. Subgraph
    visualize_subgraph_interactive(G, "Elon Musk", hops=2, output_path="subgraph_elon_musk.html")
    visualize_subgraph_interactive(G, "Microsoft", hops=2, output_path="subgraph_microsoft.html")
