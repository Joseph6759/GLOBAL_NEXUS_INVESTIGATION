import sqlite3
import pandas as pd
import networkx as nx

def run_unified_graph():
    conn = sqlite3.connect("nexus_investigation.db")
    
    print("--- [ADVANCED 3] UNIFIED CRIMINAL NETWORK GRAPH ---\n")
    
    df_bank = pd.read_sql_query("SELECT Sender_ID, Receiver_ID FROM Bank_Txns", conn)
    df_crypto = pd.read_sql_query("SELECT Sender_Wallet, Receiver_Wallet FROM Crypto_Txns", conn)
    df_inv = pd.read_sql_query("SELECT Vendor_ID, Client_ID FROM Invoices", conn)
    conn.close()

    G = nx.DiGraph()

    for _, row in df_bank.iterrows():
        G.add_edge(row["Sender_ID"], row["Receiver_ID"], type="Bank_Wire")
        
    for _, row in df_crypto.iterrows():
        G.add_edge(row["Sender_Wallet"], row["Receiver_Wallet"], type="Crypto_Transfer")
        
    for _, row in df_inv.iterrows():
        G.add_edge(row["Vendor_ID"], row["Client_ID"], type="Invoice")

    print(f"Total Nodes (Entities): {G.number_of_nodes()}")
    print(f"Total Edges (Transactions): {G.number_of_edges()}\n")

    centrality = nx.betweenness_centrality(G)
    top_nodes = sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:10]

    print("TOP 10 MASTERMIND HUBS (HIGHEST CENTRALITY IN THE CRIMINAL NETWORK):")
    for node, score in top_nodes:
        if score > 0:
            print(f"  Entity: {node} | Centrality Score: {score:.4f}")

if __name__ == "__main__":
    run_unified_graph()