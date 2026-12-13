import sqlite3
import pandas as pd
import networkx as nx

def run_crypto_analysis():
    conn = sqlite3.connect("nexus_investigation.db")

    print("--- [SECTION E] CRYPTO & BLOCKCHAIN ANALYSIS ---\n")

    df_crypto = pd.read_sql_query("SELECT * FROM Crypto_Txns", conn)
    conn.close()

    if df_crypto.empty:
        print("No crypto transactions found.")
        return

    G = nx.DiGraph()
    for index, row in df_crypto.iterrows():
        G.add_edge(row["Sender_Wallet"], row["Receiver_Wallet"], amount=row["Amount_BTC"])

    print("🚨 [RED FLAG 1] WALLET CENTRALITY (FINDING THE MASTERMINDS)")
    centrality = nx.degree_centrality(G)
    top_wallets = sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:5]
    
    for wallet, score in top_wallets:
        if score > 0:
            print(f"  Wallet: {wallet} | Centrality Score: {score:.4f} | Connections: {G.degree(wallet)}")
    print("\n")

    print("🚨 [RED FLAG 2] PEEL CHAIN DETECTION (LONGEST PATHS)")
    paths = []
    for wallet in G.nodes():
        if G.out_degree(wallet) == 1 and G.in_degree(wallet) == 0:
            path_dict = nx.shortest_path(G, source=wallet)
            longest_path = max(path_dict.values(), key=len)
            if len(longest_path) >= 4:
                paths.append(longest_path)
                
    if paths:
        best_path = max(paths, key=len)
        print(f"  Discovered Peel Chain: {' -> '.join(best_path)}")
        
        for i in range(len(best_path) - 1):
            u = best_path[i]
            v = best_path[i + 1]
            amt = G[u][v].get('amount', 0)
            print(f"    Hop {i+1}: {u} sent {amt} BTC to {v}")
    else:
        print("  No distinct peel chains detected in this dataset.")
    print("\n")

    print("🚨 [RED FLAG 3] TRACING FUNDS ENDING IN RUSSIA")
    query_russia = """
        SELECT Sender_Wallet, Receiver_Wallet, Amount_BTC
        FROM Crypto_Txns
        WHERE Receiver_Country = 'Russia'
        ORDER BY Amount_BTC DESC
        LIMIT 5
    """
    conn = sqlite3.connect("nexus_investigation.db")
    df_russia = pd.read_sql_query(query_russia, conn)
    conn.close()
    
    if not df_russia.empty:
        print(df_russia.to_string(index=False))
    else:
        print("  No direct crypto flows to Russia found.")

if __name__ == "__main__":
    run_crypto_analysis()