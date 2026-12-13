import sqlite3
import pandas as pd

def run_velocity_analysis():
    conn = sqlite3.connect("nexus_investigation.db")
    
    print("--- [ADVANCED 2] VELOCITY & BEHAVIORAL ANOMALY ---\n")
    
    query_velocity = """
        WITH DailyVolume AS (
            SELECT Sender_ID as Customer_ID, DATE(Timestamp) as Txn_Date, SUM(Amount_USD) as Daily_Total
            FROM Bank_Txns
            GROUP BY Sender_ID, DATE(Timestamp)
        ),
        CustomerStats AS (
            SELECT Customer_ID, AVG(Daily_Total) as Avg_Daily, MAX(Daily_Total) as Max_Daily
            FROM DailyVolume
            GROUP BY Customer_ID
        )
        SELECT c.Name, cs.Customer_ID, ROUND(cs.Avg_Daily, 2) as Average_Daily, cs.Max_Daily as Peak_Daily, 
               ROUND(cs.Max_Daily / cs.Avg_Daily, 2) as Velocity_Multiplier
        FROM CustomerStats cs
        JOIN Customers c ON cs.Customer_ID = c.Customer_ID
        WHERE cs.Max_Daily > (cs.Avg_Daily * 5)
          AND cs.Max_Daily > 10000
        ORDER BY Velocity_Multiplier DESC
        LIMIT 10
    """
    
    df = pd.read_sql_query(query_velocity, conn)
    if not df.empty:
        print(df.to_string(index=False))
    else:
        print("No extreme velocity anomalies detected.")
        
    conn.close()

if __name__ == "__main__":
    run_velocity_analysis()