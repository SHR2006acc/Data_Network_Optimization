from src.network.network import build_network
from src.network.visualization import draw_network
from src.network.validation import validate_network
from src.network.network_data  import  load_network_data

from src.flow.ford_fulkerson import ford_fulkerson
from src.flow.flow_validation import validate_flow


from src.flow.results import export_flow_results



filepath="data/network.csv" 
# filepath="data/sample_network.csv" # simple database for quick testing
df,info = load_network_data(filepath)

G = build_network(filepath)
draw_network(G,info)
if validate_network(G,filepath):
    print("Ready to apply Ford-Fulkerson!")

# max_flow = ford_fulkerson(G)
# print(max_flow)

    results = ford_fulkerson(G)

    export_flow_results(G, results)

    print("Maximum flow:", results["max_flow"])
    verification = validate_flow(G,results)
    
    



 
