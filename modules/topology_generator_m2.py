import json
import networkx as nx
import matplotlib.pyplot as plt
import ipaddress

def load_parsed_data2(filename):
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

def build_topology2(routers):
    G = nx.Graph()

    # Add router nodes
    for r in routers:
        G.add_node(r["hostname"], type="router")

    # Add links
    for r1, r2, bw in find_links(routers):
        G.add_edge(r1, r2, bandwidth=bw)

    return G

def draw_topology2(G, routers, validation):
    # Add ghost nodes for missing subnets BEFORE layout
    for subnet in validation["missing_subnets"]:
        ghost_node = f"Missing: {subnet}"
        G.add_node(ghost_node, type="missing")

        # Find the router that owns this subnet
        for router in routers:
            for intf in router["interfaces"]:
                subnet_key = f"{intf['ip']}/{intf['subnet']}"
                if subnet_key == subnet:
                    G.add_edge(ghost_node, router["hostname"], bandwidth=None)

    # Now compute layout with all nodes
    pos = nx.spring_layout(G, seed=42)
    edge_labels = {k: v for k, v in nx.get_edge_attributes(G, 'bandwidth').items() if v}

    # Assign colors
    node_colors = []
    duplicate_nodes = set()
    for ip, hosts in validation["duplicate_ips"].items():
        duplicate_nodes.update(hosts)

    for node in G.nodes():
        if node in duplicate_nodes:
            node_colors.append("red")       # duplicate IP issue
        elif node.startswith("Missing:"):
            node_colors.append("orange")    # missing subnet issue
        else:
            node_colors.append("lightblue") # normal router

    # Draw network
    nx.draw(G, pos, with_labels=True, node_color=node_colors, node_size=2000, font_size=9)
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)

    plt.show()