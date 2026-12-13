import sqlite3
import pandas as pd

def run_card_analysis():
    conn = sqlite3.connect("nexus_investigation.db")

    print("--- [SECTION D] CARD & GEOGRAPHIC ANALYSIS ---\n")

    print("🚨 [RED FLAG 1] ATM BURST WITHDRAWALS")
    query_bursts = """
        SELECT Customer_ID, DATE(Timestamp) as Date, COUNT(*) as Num_Withdrawals, SUM(Amount_USD) as Total_Withdrawn
        FROM Card_Txns
        WHERE Txn_Type = 'ATM'
        GROUP BY Customer_ID, DATE(Timestamp)
        HAVING COUNT(*) >= 3
        ORDER BY Total_Withdrawn DESC
    """
    df_bursts = pd.read_sql_query(query_bursts, conn)
    if not df_bursts.empty:
        print(df_bursts.to_string(index=False))
    else:
        print("No ATM bursts detected.\n")
    print("\n")

    print("🚨 [RED FLAG 2] GEOGRAPHIC ANOMALY (CARD USED OUTSIDE HOME COUNTRY)")
    query_geo = """
        SELECT c.Name, c.Country as Home_Country, 
               ct.Merchant_Country as Txn_Country, 
               ct.Merchant_Name, ct.Amount_USD, ct.Timestamp
        FROM Card_Txns ct
        JOIN Customers c ON ct.Customer_ID = c.Customer_ID
        WHERE ct.Merchant_Country != c.Country
          AND ct.Amount_USD > 1000
        ORDER BY ct.Amount_USD DESC
        LIMIT 15
    """
    df_geo = pd.read_sql_query(query_geo, conn)
    if not df_geo.empty:
        print(df_geo.to_string(index=False))
    else:
        print("No geographic anomalies detected.\n")

    conn.close()

if __name__ == "__main__":
    run_card_analysis()