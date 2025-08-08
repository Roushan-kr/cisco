import os
import json
from ciscoconfparse2 import CiscoConfParse
from modules.folder_parser_dump_m1 import parse_directory
from modules.folder_parser_dump_m2 import parse_directory2
from modules.topology_generator_m1 import build_topology1, draw_topology1, load_parsed_data1
from modules.topology_generator_m2 import build_topology2, draw_topology2, load_parsed_data2
from modules.interactive_topology import build_topology_IT, draw_interactive_IT, load_parsed_data3

from modules.interactive_topology_sumulation import build_topology_SM, draw_interactive_SM,  simulate_link_failure_SM, simulate_load_overload_SM,load_parsed_data_SM

from modules.interactive_topology_sumulation_ext import build_topology_EX, draw_interactive_EX, load_parsed_data_EX, simulate_traffic_EX 

def m1():
    conf_dir = "./configs"
    network_data = parse_directory(conf_dir)
    
     # Save output to JSON
    with open("parsed_network_m1.json", "w") as f:
        json.dump(network_data, f, indent=4)

    routers1 = load_parsed_data1("./parsed_network_m1.json")
    print(f"Parsed {len(routers1)} routers from configuration files.")
    G = build_topology1(routers1)
    draw_topology1(G)


def m2():
    conf_dir = "./configs"
    network_data = parse_directory2(conf_dir)

    # Save output to JSON
    with open("parsed_network_m2.json", "w") as f:
        json.dump(network_data, f, indent=4)

    data = load_parsed_data2("./parsed_network_m2.json")
    routers = data["routers"]
    validation = data["validation"]
    G = build_topology2(routers)
    draw_topology2(G, routers, validation)

def m3():
    conf_dir = "./configs"
    network_data = parse_directory2(conf_dir)

    # Save output to JSON
    with open("parsed_network_m3.json", "w") as f:
        json.dump(network_data, f, indent=4)

    data = load_parsed_data3("./parsed_network_m3.json")
    routers = data["routers"]
    validation = data["validation"]
    G = build_topology_IT(routers, validation)
    draw_interactive_IT(G)

def m4():
    conf_dir = "./configs"
    network_data = parse_directory2(conf_dir)

    # Save output to JSON
    with open("parsed_network_m4.json", "w") as f:
        json.dump(network_data, f, indent=4)

    data = load_parsed_data_SM("./parsed_network_m4.json")
    routers = data["routers"]
    validation = data["validation"]
    G = build_topology_SM(routers, validation)
    
     # --- Example Simulation ---
    simulate_link_failure_SM(G, "R1", "R2")       # Fail link between R1 & R2
    simulate_load_overload_SM(G, "R2", "R3")      # Overload link between R2 & R3
    # restore_link_SM(G, "R1", "R2")              # Uncomment to restore link

    # --- Draw Interactive Topology ---
    draw_interactive_SM(G)
    # check network_topology.html

def m5():
    conf_dir = "./configs"
    network_data = parse_directory2(conf_dir)

    # Save output to JSON
    with open("parsed_network_m5.json", "w") as f:
        json.dump(network_data, f, indent=4)

    data = load_parsed_data2("./parsed_network_m5.json")
    routers = data["routers"]
    validation = data["validation"]
    G = build_topology_EX(routers, validation)
    
    # --- Simulate traffic & get recommendations --- 
    recs = simulate_traffic_EX(G)
    
    # --- Draw Interactive Topology ---
    draw_interactive_EX(G)

    print("\n--- Simulation Recommendations ---")
    for r in recs:
        print(r)
        
        
if __name__ == "__main__":
#    m1()
#    m2()
#    m3()
#    m4()
   m5()
