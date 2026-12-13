import sqlite3
import pandas as pd

def run_aml_detection():
    conn = sqlite3.connect("nexus_investigation.db")

    print("--- [SECTION C] AML TRANSACTION DETECTION ---\n")

    print("🚨 [RED FLAG 1] STRUCTURING (SMURFING) - Deposits just under $10k")
    query_structuring = """
        SELECT Sender_ID, COUNT(*) as Num_Deposits, SUM(Amount_USD) as Total_Amount
        FROM Bank_Txns
        WHERE Txn_Type = 'Deposit' 
          AND Amount_USD BETWEEN 9000 AND 9999
        GROUP BY Sender_ID
        HAVING COUNT(*) >= 3
        ORDER BY Total_Amount DESC
    """
    df_struct = pd.read_sql_query(query_structuring, conn)
    if not df_struct.empty:
        print(df_struct.to_string(index=False))
    else:
        print("No structuring detected in this dataset.\n")
    print("\n")

    print("🚨 [RED FLAG 2] RAPID MOVEMENT (MULE ACCOUNTS)")
    query_mules = """
        SELECT T1.Receiver_ID as Mule_Account, 
               T1.Amount_USD as Money_In, T1.Timestamp as In_Time,
               T2.Amount_USD as Money_Out, T2.Timestamp as Out_Time
        FROM Bank_Txns T1
        JOIN Bank_Txns T2 ON T1.Receiver_ID = T2.Sender_ID
        WHERE T1.Amount_USD > 5000 
          AND T2.Amount_USD > 4500
          AND T2.Timestamp >= T1.Timestamp
          AND (julianday(T2.Timestamp) - julianday(T1.Timestamp)) * 24 <= 48
        LIMIT 10
    """
    df_mules = pd.read_sql_query(query_mules, conn)
    if not df_mules.empty:
        print(df_mules.to_string(index=False))
    else:
        print("No rapid movement detected.\n")
    print("\n")

    print("🚨 [RED FLAG 3] HIGH-RISK CORRIDORS (FLOWS TO/FROM RUSSIA)")
    query_corridors = """
        SELECT b.Txn_ID, c_sender.Name as Sender, c_sender.Country as Sender_Country,
               c_receiver.Name as Receiver, c_receiver.Country as Receiver_Country,
               b.Amount_USD, b.Timestamp
        FROM Bank_Txns b
        JOIN Customers c_sender ON b.Sender_ID = c_sender.Customer_ID
        JOIN Customers c_receiver ON b.Receiver_ID = c_receiver.Customer_ID
        WHERE c_sender.Country = 'Russia' OR c_receiver.Country = 'Russia'
        ORDER BY b.Amount_USD DESC
        LIMIT 10
    """
    df_corridors = pd.read_sql_query(query_corridors, conn)
    if not df_corridors.empty:
        print(df_corridors.to_string(index=False))
    else:
        print("No high-risk corridor transactions found.\n")
    print("\n")

    print("🚨 [RED FLAG 4] FAN-IN NETWORKS (MANY SENDERS TO ONE RECEIVER)")
    query_fan_in = """
        SELECT Receiver_ID, COUNT(DISTINCT Sender_ID) as Unique_Senders, SUM(Amount_USD) as Total_Received
        FROM Bank_Txns
        GROUP BY Receiver_ID
        HAVING Unique_Senders >= 5
        ORDER BY Total_Received DESC
        LIMIT 5
    """
    df_fan = pd.read_sql_query(query_fan_in, conn)
    if not df_fan.empty:
        print(df_fan.to_string(index=False))
    else:
        print("No fan-in networks detected.\n")
        
    conn.close()

if __name__ == "__main__":
    run_aml_detection()