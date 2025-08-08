import os
import json
from collections import defaultdict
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

    # VLANs
    vlans = []
    for vlan in parse.find_objects(r"^vlan "):
        vlan_id = vlan.text.split()[1]
        vlans.append(vlan_id)

    # Routing protocols
    routing_protocols = []
    if parse.find_objects(r"^router ospf"):
        routing_protocols.append("OSPF")
    if parse.find_objects(r"^router bgp"):
        routing_protocols.append("BGP")

    return {
        "hostname": hostname,
        "interfaces": interfaces,
        "vlans": vlans,
        "routing_protocols": routing_protocols
    }

def parse_directory2(directory_path):
    """Parse all config files in a directory and detect duplicates/missing."""
    routers = []
    ip_map = defaultdict(list)  # IP -> list of hostnames

    # First pass: parse all routers
    for file_name in os.listdir(directory_path):
        if file_name.endswith(".dump"):
            file_path = os.path.join(directory_path, file_name)
            router_data = parse_config(file_path)
            routers.append(router_data)

            # Track IPs for duplicates
            for intf in router_data["interfaces"]:
                if intf["ip"]:
                    ip_map[intf["ip"]].append(router_data["hostname"])

    # Detect duplicates
    duplicates = {ip: hosts for ip, hosts in ip_map.items() if len(hosts) > 1}

    # Detect missing configs (subnets that appear only once)
    subnet_count = defaultdict(int)
    for r in routers:
        for intf in r["interfaces"]:
            if intf["subnet"]:
                subnet_key = f"{intf['ip']}/{intf['subnet']}"
                subnet_count[subnet_key] += 1
    missing_subnets = [subnet for subnet, count in subnet_count.items() if count == 1]

    return {
        "routers": routers,
        "validation": {
            "duplicate_ips": duplicates,
            "missing_subnets": missing_subnets
        }
    }
