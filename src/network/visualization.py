
import networkx as nx
import matplotlib.pyplot as plt


def draw_network(G, info, output_path="figures/network_structure.png"):

    # 1. Identify network levels
    # Each level contains nodes with the same distance from the source.
    source = info["sources"][0]

    levels = {}

    for node in G.nodes():
        if nx.has_path(G, source, node):
            level = nx.shortest_path_length(G, source, node)
            levels.setdefault(level, []).append(node)

    # Sort nodes within each level
    for nodes in levels.values():
        nodes.sort()

    # 2. Assign positions automatically
    pos = {}

    for level, nodes in levels.items():

        offset = (len(nodes) - 1) / 2

        for i, node in enumerate(nodes):
            pos[node] = (level * 3, offset - i)

    # 3. Assign node colors
    colors = []

    for node in G.nodes():

        if node in info["sources"] or node in info["sinks"]:
            colors.append("#E74C3C")
        else:
            colors.append("#3498DB")

    # 4. Draw graph
    plt.figure(figsize=(20, 12))

    nx.draw_networkx_nodes(
        G, pos,
        node_color=colors,
        node_size=1100,
        edgecolors="black",
        linewidths=0.8
    )

    nx.draw_networkx_labels(
        G, pos,
        font_size=9,
        font_weight="bold"
    )

    nx.draw_networkx_edges(
        G, pos,
        arrows=True,
        arrowsize=12,
        width=0.9,
        alpha=0.45,
        connectionstyle="arc3,rad=0.05",
        node_size=1100
    )

    # 5. Add level titles
    for level, nodes in levels.items():

        plt.text(
            level * 3,
            max((len(n) - 1) / 2 for n in levels.values()) + 2,
            f"LEVEL {level}",
            ha="center",
            fontsize=11,
            fontweight="bold"
        )

    # 6. Title and save
    plt.title(
        "Network Structure",
        fontsize=17,
        fontweight="bold"
    )

    plt.axis("off")
    plt.tight_layout()

    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.show()
