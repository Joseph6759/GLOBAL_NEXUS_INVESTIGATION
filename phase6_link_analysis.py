import sqlite3
import pandas as pd

def run_link_analysis():
    conn = sqlite3.connect("nexus_investigation.db")

    print("--- [SECTION G] CROSS-FILE LINK ANALYSIS ---\n")

    print("🚨 [LINK 1] FIAT-TO-CRYPTO CONVERSION")
    query_fiat_crypto = """
        SELECT b.Receiver_ID as Suspect_ID, c.Name, 
               b.Amount_USD as Fiat_Received, b.Timestamp as Fiat_Time,
               cr.Amount_BTC as Crypto_Sent, cr.Timestamp as Crypto_Time
        FROM Bank_Txns b
        JOIN Crypto_Txns cr ON b.Receiver_ID = SUBSTR(cr.Sender_Wallet, 3, 3) 
        JOIN Customers c ON b.Receiver_ID = c.Customer_ID
        WHERE b.Amount_USD > 10000
          AND cr.Timestamp >= b.Timestamp
          AND (julianday(cr.Timestamp) - julianday(b.Timestamp)) * 24 <= 48
        ORDER BY b.Amount_USD DESC
        LIMIT 10
    """
    df_link1 = pd.read_sql_query(query_fiat_crypto, conn)
    if not df_link1.empty:
        print(df_link1.to_string(index=False))
    else:
        print("No direct Fiat-to-Crypto links detected.\n")
    print("\n")

    print("🚨 [LINK 2] FAKE INVOICE TO CRYPTO CASH-OUT")
    query_invoice_crypto = """
        SELECT i.Invoice_ID, i.Vendor_ID, c_vendor.Name as Vendor_Name,
               i.Amount_USD, i.Status,
               cr.Receiver_Wallet, cr.Amount_BTC, cr.Receiver_Country
        FROM Invoices i
        JOIN Customers c_vendor ON i.Vendor_ID = c_vendor.Customer_ID
        JOIN Crypto_Txns cr ON SUBSTR(cr.Sender_Wallet, 3, 3) = SUBSTR(i.Vendor_ID, -3)
        WHERE i.Amount_USD > 20000
        ORDER BY i.Amount_USD DESC
        LIMIT 10
    """
    df_link2 = pd.read_sql_query(query_invoice_crypto, conn)
    if not df_link2.empty:
        print(df_link2.to_string(index=False))
    else:
        print("No invoice-to-crypto links detected.\n")
    print("\n")

    print("🚨 [LINK 3] THE MASTERMIND TIMELINE (ALL ACTIVITY FOR A HIGH-RISK PEP)")
    query_timeline = """
        SELECT 'BANK' as Source, Txn_ID as ID, Amount_USD as Amount, Timestamp
        FROM Bank_Txns 
        WHERE Sender_ID = 'CUS-10227' OR Receiver_ID = 'CUS-10227'
        
        UNION ALL
        
        SELECT 'INVOICE' as Source, Invoice_ID as ID, Amount_USD as Amount, Timestamp
        FROM Invoices
        WHERE Vendor_ID = 'CUS-10227' OR Client_ID = 'CUS-10227'
        
        ORDER BY Timestamp ASC
    """
    df_link3 = pd.read_sql_query(query_timeline, conn)
    if not df_link3.empty:
        print(df_link3.to_string(index=False))
    else:
        print("No timeline activity found for this suspect.\n")

    conn.close()

if __name__ == "__main__":
    run_link_analysis()

