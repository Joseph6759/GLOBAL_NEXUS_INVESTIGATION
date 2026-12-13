import sqlite3
import pandas as pd

def build_master_evidence():
    conn = sqlite3.connect("nexus_investigation.db")

    df_master = pd.read_sql_query("SELECT Customer_ID, Name, Country, KYC_Risk_Level, PEP_Status FROM Customers", conn)

    df_master["Flag_PEP"] = df_master["PEP_Status"].apply(lambda x: 1 if x == "Yes" else 0)
    df_master["Flag_HighRisk"] = df_master["KYC_Risk_Level"].apply(lambda x: 1 if x == "High" else 0)

    query_struct = """
        SELECT Sender_ID as Customer_ID, COUNT(*) as Struct_Count
        FROM Bank_Txns
        WHERE Txn_Type = 'Deposit' AND Amount_USD BETWEEN 9000 AND 9999
        GROUP BY Sender_ID HAVING COUNT(*) >= 3
    """
    df_struct = pd.read_sql_query(query_struct, conn)
    df_master = df_master.merge(df_struct, on="Customer_ID", how="left")
    df_master["Flag_Structuring"] = df_master["Struct_Count"].notnull().astype(int)
    df_master.drop(columns=["Struct_Count"], inplace=True)

    query_crypto = """
        SELECT SUBSTR(Sender_Wallet, 3, 3) as ID_Suffix, SUM(Amount_BTC) as Total_BTC
        FROM Crypto_Txns
        GROUP BY Sender_Wallet HAVING SUM(Amount_BTC) > 5
    """
    df_crypto = pd.read_sql_query(query_crypto, conn)
    df_master["ID_Suffix"] = df_master["Customer_ID"].str[-3:]
    df_master = df_master.merge(df_crypto, on="ID_Suffix", how="left")
    df_master["Flag_Crypto"] = df_master["Total_BTC"].notnull().astype(int)
    df_master.drop(columns=["ID_Suffix", "Total_BTC"], inplace=True)

    query_atm = """
        SELECT Customer_ID, COUNT(*) as ATM_Count
        FROM Card_Txns
        WHERE Txn_Type = 'ATM'
        GROUP BY Customer_ID, DATE(Timestamp) HAVING COUNT(*) >= 3
    """
    df_atm = pd.read_sql_query(query_atm, conn)
    df_master = df_master.merge(df_atm, on="Customer_ID", how="left")
    df_master["Flag_ATM_Burst"] = df_master["ATM_Count"].notnull().astype(int)
    df_master.drop(columns=["ATM_Count"], inplace=True)

    df_master["Total_Risk_Score"] = (
        (df_master["Flag_PEP"] * 30) +
        (df_master["Flag_HighRisk"] * 20) +
        (df_master["Flag_Structuring"] * 20) +
        (df_master["Flag_Crypto"] * 15) +
        (df_master["Flag_ATM_Burst"] * 15)
    )

    df_master = df_master.sort_values(by="Total_Risk_Score", ascending=False)
    df_final = df_master[["Customer_ID", "Name", "Country", "PEP_Status", "Total_Risk_Score", "Flag_PEP", "Flag_HighRisk", "Flag_Structuring", "Flag_Crypto", "Flag_ATM_Burst"]]
    
    df_top50 = df_final.head(50)
    df_top50.to_csv("MASTER_EVIDENCE_FILE.csv", index=False)

    print(df_top50.head(5).to_string(index=False))

    conn.close()

if __name__ == "__main__":
    build_master_evidence()