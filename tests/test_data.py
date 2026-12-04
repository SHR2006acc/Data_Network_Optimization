# from validate_data import validate

# def test_dataset():
#     validate()


# import src.network as net
# import src.visualization as vis

from src.network.network import build_network
from src.network.visualization import draw_network
from src.network.validation import validate_network
from src.network.network_data  import  load_network_data
from src.flow.ford_fulkerson import ford_fulkerson
from src.flow.results import export_results



# filepath="data/network.csv" 
filepath="data/sample_network.csv" 
df,info = load_network_data(filepath)

G = build_network(filepath)
draw_network(G,info)
# if validate_network(G,filepath):
#     print("Ready to apply Ford-Fulkerson!")

# max_flow = ford_fulkerson(G)
# print(max_flow)

results = ford_fulkerson(G, "S", "T")

export_results(G, results)

print("Maximum flow:", results["max_flow"])



 
