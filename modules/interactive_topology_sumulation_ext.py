import json
import ipaddress
import networkx as nx
import random
from pyvis.network import Network

def load_parsed_data_EX(filename):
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

def build_topology_EX(routers, validation):
    G = nx.Graph()

    # Add routers with details
    for router in routers:
        tooltip = f"<b>{router['hostname']}</b><br>"
        tooltip += "<b>Interfaces:</b><br>"
        for intf in router["interfaces"]:
            tooltip += f"{intf['name']} - {intf['ip']}/{intf['subnet']} (BW: {intf['bandwidth']})<br>"
        tooltip += f"<b>VLANs:</b> {', '.join(router['vlans']) if router['vlans'] else 'None'}<br>"
        tooltip += f"<b>Protocols:</b> {', '.join(router['routing_protocols']) if router['routing_protocols'] else 'None'}"

        G.add_node(router["hostname"], title=tooltip, color="lightblue")

    # Add ghost nodes for missing subnets
    for subnet in validation["missing_subnets"]:
        ghost_node = f"Missing: {subnet}"
        for router in routers:
            for intf in router["interfaces"]:
                subnet_key = f"{intf['ip']}/{intf['subnet']}"
                if subnet_key == subnet:
                    G.add_node(ghost_node, title=f"<b>Missing Subnet:</b><br>{subnet}", color="orange")
                    G.add_edge(ghost_node, router["hostname"], color="orange")

    # Add router-to-router links
    for r1, r2, bw in find_links(routers):
        G.add_edge(r1, r2, title=f"Bandwidth: {bw} kbps", color="white", bandwidth=bw, traffic=0)

    return G

def simulate_traffic_EX(G):
    """Assign random traffic to each link and update color based on load."""
    recommendations = []
    for u, v, data in G.edges(data=True):
        if "bandwidth" in data and data["bandwidth"]:
            bw = data["bandwidth"]
            traffic = random.randint(int(bw * 0.5), int(bw * 2))  # random load 50% to 200%
            data["traffic"] = traffic
            data["title"] += f"<br>Current Load: {traffic} kbps"

            if traffic > bw * 1.5:
                data["color"] = "red"  # Link failure
                recommendations.append(f"Link {u}-{v} FAILED. Consider rerouting traffic.")
            elif traffic > bw:
                data["color"] = "yellow"  # Overloaded
                recommendations.append(f"Link {u}-{v} overloaded. Suggest using backup link.")
            else:
                data["color"] = "white"  # Normal
    return recommendations

def draw_interactive_EX(G, output_file="network_topology.html"):
    net = Network(height="700px", width="100%", bgcolor="#222222", font_color="white")
    net.from_nx(G)
    net.show_buttons(filter_=["physics"])
    net.write_html(output_file)
    print(f"Interactive topology saved to {output_file}")

