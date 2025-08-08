from ciscoconfparse2 import CiscoConfParse

# Load config
parse = CiscoConfParse("./configs/r1_config.dump")

# Extract hostname
hostname = parse.find_objects(r"^hostname")[0].text.split()[1]

# Extract interfaces
interfaces = []
for intf in parse.find_objects(r"^interface "):
    intf_name = intf.text.split()[1]
    ip_addr = None
    subnet = None
    bandwidth = None
    for child in intf.children:
        if child.text.strip().startswith("ip address"):
            _, _, ip_addr, subnet = child.text.strip().split()
        elif child.text.strip().startswith("bandwidth"):
            _, bw = child.text.strip().split()
            bandwidth = int(bw)
    interfaces.append({
        "name": intf_name,
        "ip": ip_addr,
        "subnet": subnet,
        "bandwidth": bandwidth
    })

# Extract routing protocols
routing_protocols = []
if parse.find_objects(r"^router ospf"):
    routing_protocols.append("OSPF")
if parse.find_objects(r"^router bgp"):
    routing_protocols.append("BGP")

# Final structured output
network_data = {
    "hostname": hostname,
    "interfaces": interfaces,
    "routing_protocols": routing_protocols
}

print(network_data)
