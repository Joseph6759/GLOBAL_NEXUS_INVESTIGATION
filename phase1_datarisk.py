import sqlite3
import pandas as pd

def run_phase_1():
    conn = sqlite3.connect("nexus_investigation.db")
    
    files = {
        "Customers": "Customers.csv",
        "Bank_Txns": "Bank_Transactions.csv",
        "Card_Txns": "Card_Transactions.csv",
        "Crypto_Txns": "Crypto_Transactions.csv",
        "Invoices": "Invoices.csv"
    }
    
    for table_name, file_name in files.items():
        try:
            df = pd.read_csv(file_name)
            df.to_sql(table_name, conn, if_exists="replace", index=False)
            print(f"Loaded {table_name}: {len(df)} rows.")
        except FileNotFoundError:
            print(f"ERROR: {file_name} not found.")

    print("\n--- [SECTION A] REFERENTIAL INTEGRITY CHECK ---")
    query_integrity = """
        SELECT DISTINCT b.Sender_ID 
        FROM Bank_Txns b
        LEFT JOIN Customers c ON b.Sender_ID = c.Customer_ID
        WHERE c.Customer_ID IS NULL
    """
    df_orphans = pd.read_sql_query(query_integrity, conn)
    
    if not df_orphans.empty:
        print(f"ALERT: Found {len(df_orphans)} Bank Sender IDs not in Customers table.")
    else:
        print("PASS: All Bank Sender IDs are valid.")

    print("\n--- [SECTION B] WEIGHTED RISK SCORING ---")
    
    query_flow = """
        WITH SenderFlow AS (
            SELECT Sender_ID as Customer_ID, SUM(Amount_USD) as Total_Sent
            FROM Bank_Txns GROUP BY Sender_ID
        ),
        ReceiverFlow AS (
            SELECT Receiver_ID as Customer_ID, SUM(Amount_USD) as Total_Received
            FROM Bank_Txns GROUP BY Receiver_ID
        )
        SELECT c.Customer_ID, c.Name, c.Country, c.KYC_Risk_Level, c.PEP_Status, c.Declared_Income,
               COALESCE(s.Total_Sent, 0) as Total_Sent,
               COALESCE(r.Total_Received, 0) as Total_Received,
               (COALESCE(s.Total_Sent, 0) + COALESCE(r.Total_Received, 0)) as Total_Volume
        FROM Customers c
        LEFT JOIN SenderFlow s ON c.Customer_ID = s.Customer_ID
        LEFT JOIN ReceiverFlow r ON c.Customer_ID = r.Customer_ID
    """
    df_flow = pd.read_sql_query(query_flow, conn)
    
    def calculate_risk(row):
        score = 0
        if row["PEP_Status"] == "Yes": score += 50
        if row["KYC_Risk_Level"] == "High": score += 30
        if row["Total_Volume"] > (row["Declared_Income"] * 5): score += 20
        return score
        
    df_flow["Risk_Score"] = df_flow.apply(calculate_risk, axis=1)
    top_risk = df_flow.sort_values(by="Risk_Score", ascending=False)
    
    print("TOP 10 HIGHEST RISK CUSTOMERS:")
    print(top_risk[["Customer_ID", "Name", "Country", "Risk_Score", "KYC_Risk_Level", "PEP_Status", "Declared_Income", "Total_Volume"]].head(10).to_string(index=False))

    conn.close()

if __name__ == "__main__":
    run_phase_1()