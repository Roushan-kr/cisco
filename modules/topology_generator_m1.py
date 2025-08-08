# Each interface IP that connects to another router will have a matching subnet.
# We’ll treat every router as a node and every link between routers as an edge.
# We’ll store bandwidth as an edge attribute.

import json
import networkx as nx
import matplotlib.pyplot as plt
import ipaddress

def load_parsed_data1(filename):
    with open(filename) as f:
        return json.load(f)

def find_links(routers):
    """Find connections between routers based on matching subnets."""
    links = []
    for i, r1 in enumerate(routers):
        for r2 in routers[i+1:]:
            for intf1 in r1["interfaces"]:
                if intf1["ip"] and intf1["subnet"]:
                    net1 = ipaddress.IPv4Interface(f'{intf1["ip"]}/{intf1["subnet"]}').network
                    for intf2 in r2["interfaces"]:
                        if intf2["ip"] and intf2["subnet"]:
                            net2 = ipaddress.IPv4Interface(f'{intf2["ip"]}/{intf2["subnet"]}').network
                            if net1 == net2:
                                links.append((r1["hostname"], r2["hostname"], intf1["bandwidth"]))
    return links

def build_topology1(routers):
    G = nx.Graph()

    # Add router nodes
    for r in routers:
        G.add_node(r["hostname"], type="router")

    # Add links
    for r1, r2, bw in find_links(routers):
        G.add_edge(r1, r2, bandwidth=bw)

    return G

def draw_topology1(G):
    pos = nx.spring_layout(G, seed=42)  # Layout for graph
    edge_labels = nx.get_edge_attributes(G, 'bandwidth')

    nx.draw(G, pos, with_labels=True, node_color="lightblue", node_size=2000, font_size=10)
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)
    plt.show()
