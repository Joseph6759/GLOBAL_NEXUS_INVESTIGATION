import sqlite3
import pandas as pd

def run_end_to_end_trace():
    conn = sqlite3.connect("nexus_investigation.db")
    
    print("--- [ADVANCED 1] FIAT -> CRYPTO -> CASH TRACE ---\n")
    
    query_trace = """
        SELECT 
            c.Name as Suspect, 
            b.Amount_USD as Wire_In, 
            b.Timestamp as Wire_Time,
            cr.Amount_BTC as Crypto_Sent,
            cr.Timestamp as Crypto_Time,
            ct.Amount_USD as Cash_Out,
            ct.Timestamp as Cash_Time
        FROM Customers c
        JOIN Bank_Txns b ON c.Customer_ID = b.Receiver_ID
        JOIN Crypto_Txns cr ON SUBSTR(cr.Sender_Wallet, 3, 3) = SUBSTR(c.Customer_ID, -3)
        JOIN Card_Txns ct ON c.Customer_ID = ct.Customer_ID
        WHERE b.Amount_USD > 5000 
          AND cr.Timestamp >= b.Timestamp
          AND ct.Timestamp >= cr.Timestamp
          AND ct.Txn_Type = 'ATM'
          AND (julianday(cr.Timestamp) - julianday(b.Timestamp)) * 24 <= 72
        ORDER BY b.Amount_USD DESC
        LIMIT 10
    """
    
    df = pd.read_sql_query(query_trace, conn)
    if not df.empty:
        print(df.to_string(index=False))
    else:
        print("No continuous Fiat -> Crypto -> Cash chains found.")
        
    conn.close()

if __name__ == "__main__":
    run_end_to_end_trace()