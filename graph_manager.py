# graph_manager.py
import networkx as nx
from utils import print_step

def build_graph(triples):
    print_step("PHASE 4 - GRAPH CONSTRUCTION")
    G = nx.MultiDiGraph()
    
    print("[1/2] Adding nodes and edges to NetworkX...")
    for item in triples:
        if len(item) == 3:
            s, p, o = item
            # Simple Deduplication: strip and title case
            s_node = s.strip().title()
            o_node = o.strip().title()
            G.add_edge(s_node, o_node, relation=p.strip().upper())
        else:
            print(f"    - Skipping invalid triple: {item}")
    
    print(f"[2/2] Graph Statistics: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges.")
    return G
