# GLOBAL_NEXUS_INVESTIGATIONl
# 🌍 Project Nexus: Global FinCrime Threat Matrix

An advanced, multi-domain Financial Crime Intelligence platform built in Python. Project Nexus simulates a multinational financial institution, linking traditional banking, card transactions, cryptocurrency ledgers, KYC/PEP profiles, and corporate invoices to uncover complex money laundering syndicates.

## 🚀 Key Features

*   **Multi-Domain Data Ingestion:** Integrates 5 distinct datasets (Customers, Bank Wires, Card Txns, Crypto Txns, Invoices) into a unified SQLite database.
*   **Risk Profiling & PEP Screening:** Calculates weighted risk scores for customers based on PEP status, high-risk jurisdictions, and massive income mismatches.
*   **AML Detection Heuristics:** Uses advanced SQL (SELF JOINS, CTEs) to detect Structuring (Smurfing), Rapid Pass-Through (Mule Accounts), and High-Risk Corridors.
*   **Crypto Link Analysis:** Utilizes Graph Theory (`NetworkX`) to calculate Wallet Centrality, detect automated Peel Chains, and trace funds flowing to sanctioned jurisdictions.
*   **Invoice Reconciliation:** Cross-references corporate invoices against bank wires to detect shell companies, round-number fraud, and unreconciled payments.
*   **Cross-File Link Analysis:** Connects fiat bank wires to crypto exchanges and ATM cash-outs to build a complete chronological timeline of a criminal network.
*   **3D Global Threat Matrix:** A fully interactive, auto-rotating 3D Earth built with `Three.js` and `Globe.gl` that visualizes the global flow of dirty money in real-time.

## 🛠️ Technology Stack

*   **Data Processing:** Python, Pandas, NumPy
*   **Database:** SQLite (Relational SQL Queries)
*   **Graph Analytics:** NetworkX
*   **Frontend/3D Visualization:** HTML, CSS, JavaScript, Three.js, Three-Globe
*   **Local Server:** Python `http.server`

## 📂 Project Structure

*   `phase1_data_and_risk.py` - Ingests CSVs and calculates baseline risk scores.
*   `phase2_aml_detection.py` - SQL queries to find structuring and mule accounts.
*   `phase3_card_analysis.py` - Detects ATM bursts and geographic anomalies.
*   `phase4_crypto_analysis.py` - Graph theory analysis of crypto wallets.
*   `phase5_invoice_analysis.py` - Reconciling invoices against bank wires.
*   `phase6_link_analysis.py` - Cross-domain money tracing (Fiat -> Crypto -> Cash).
*   `phase7_end_to_end_trace.py` - Traces the complete laundering lifecycle.
*   `phase8_velocity_analysis.py` - Identifies sudden behavioral anomalies.
*   `phase9_unified_graph.py` - Connects every entity into one massive network graph.
*   `phase10_master_evidence.py` - Generates the final `MASTER_EVIDENCE_FILE.csv`.
*   `generate_globe_data.py` - Extracts GPS coordinates for the 3D map.
*   `globe.html` - The 3D Rotating Earth dashboard.

## ⚙️ How to Run the Investigation

1. Clone the repository:
   ```bash
