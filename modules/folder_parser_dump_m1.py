import os
import json
from ciscoconfparse2 import CiscoConfParse

def parse_config(file_path):
    """Parse a single Cisco router config file."""
    parse = CiscoConfParse(file_path)

    # Hostname
    hostname_obj = parse.find_objects(r"^hostname")
    hostname = hostname_obj[0].text.split()[1] if hostname_obj else os.path.basename(file_path)

    # Interfaces
    interfaces = []
    for intf in parse.find_objects(r"^interface "):
        intf_name = intf.text.split()[1]
        ip_addr = None
        subnet = None
        bandwidth = None
        for child in intf.children:
            line = child.text.strip()
            if line.startswith("ip address"):
                _, _, ip_addr, subnet = line.split()
            elif line.startswith("bandwidth"):
                _, bw = line.split()
                bandwidth = int(bw)
        interfaces.append({
            "name": intf_name,
            "ip": ip_addr,
            "subnet": subnet,
            "bandwidth": bandwidth
        })

    # Routing protocols
    routing_protocols = []
    if parse.find_objects(r"^router ospf"):
        routing_protocols.append("OSPF")
    if parse.find_objects(r"^router bgp"):
        routing_protocols.append("BGP")

    return {
        "hostname": hostname,
        "interfaces": interfaces,
        "routing_protocols": routing_protocols
    }

def parse_directory(directory_path):
    """Parse all config files in a directory."""
    routers = []
    for file_name in os.listdir(directory_path):
        if file_name.endswith(".dump"):
            file_path = os.path.join(directory_path, file_name)
            router_data = parse_config(file_path)
            routers.append(router_data)
    return routers
