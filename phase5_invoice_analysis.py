import sqlite3
import pandas as pd

def run_invoice_analysis():
    conn = sqlite3.connect("nexus_investigation.db")

    print("--- [SECTION F] INVOICE VERIFICATION & CORPORATE FRAUD ---\n")

    print("🚨 [RED FLAG 1] VENDORS BILLING ONLY ONE CLIENT (SHELL COMPANIES)")
    query_shell = """
        SELECT Vendor_ID, COUNT(DISTINCT Client_ID) as Unique_Clients, SUM(Amount_USD) as Total_Billed
        FROM Invoices
        GROUP BY Vendor_ID
        HAVING Unique_Clients = 1
        ORDER BY Total_Billed DESC
        LIMIT 5
    """
    df_shell = pd.read_sql_query(query_shell, conn)
    if not df_shell.empty:
        print(df_shell.to_string(index=False))
    else:
        print("No single-client vendors detected.\n")
    print("\n")

    print("🚨 [RED FLAG 2] HIGH-VALUE / ROUND-NUMBER INVOICES")
    query_round = """
        SELECT Invoice_ID, Vendor_ID, Client_ID, Amount_USD, Status
        FROM Invoices
        WHERE Amount_USD >= 50000 AND Amount_USD % 1000 = 0
        ORDER BY Amount_USD DESC
        LIMIT 10
    """
    df_round = pd.read_sql_query(query_round, conn)
    if not df_round.empty:
        print(df_round.to_string(index=False))
    else:
        print("No round-number high-value invoices found.\n")
    print("\n")

    print("🚨 [RED FLAG 3] UNPAID-BUT-MARKED-PAID (NO MATCHING WIRE)")
    query_reconcile = """
        SELECT i.Invoice_ID, i.Vendor_ID, i.Client_ID, i.Amount_USD, i.Status
        FROM Invoices i
        LEFT JOIN Bank_Txns b 
            ON i.Client_ID = b.Sender_ID 
            AND i.Vendor_ID = b.Receiver_ID 
            AND i.Amount_USD = b.Amount_USD
        WHERE i.Status = 'Paid' 
          AND b.Txn_ID IS NULL
        LIMIT 10
    """
    df_reconcile = pd.read_sql_query(query_reconcile, conn)
    if not df_reconcile.empty:
        print(df_reconcile.to_string(index=False))
    else:
        print("No unreconciled 'Paid' invoices found.\n")
    print("\n")

    print("🚨 [RED FLAG 4] INVOICES INVOLVING HIGH-RISK JURISDICTIONS")
    query_geo = """
        SELECT i.Invoice_ID, c_vendor.Name as Vendor, c_vendor.Country as Vendor_Country,
               c_client.Name as Client, c_client.Country as Client_Country,
               i.Amount_USD, i.Status
        FROM Invoices i
        JOIN Customers c_vendor ON i.Vendor_ID = c_vendor.Customer_ID
        JOIN Customers c_client ON i.Client_ID = c_client.Customer_ID
        WHERE c_vendor.Country = 'Russia' 
           OR c_client.Country = 'Russia'
           OR c_vendor.KYC_Risk_Level = 'High'
           OR c_client.KYC_Risk_Level = 'High'
        ORDER BY i.Amount_USD DESC
        LIMIT 10
    """
    df_geo = pd.read_sql_query(query_geo, conn)
    if not df_geo.empty:
        print(df_geo.to_string(index=False))
    else:
        print("No high-risk invoices found.\n")

    conn.close()

if __name__ == "__main__":
    run_invoice_analysis()