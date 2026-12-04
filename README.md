# StockWise Pro — Digital Inventory & Sales Management Prototype

An online-retailer-focused college prototype with a compact navigation, persistent local database, stock alerts, transaction-driven charts, and downloadable PDF invoices.

## Run on Windows
1. Extract this ZIP.
2. Open CMD in the extracted folder.
3. Run:
   ```bat
   python -m pip install -r requirements.txt
   python -m streamlit run app.py
   ```
4. Open the local URL shown by Streamlit (usually http://localhost:8501).

The original five-page workflow and invoice design are retained. Categories and suppliers are searchable, reusable options; type a new value and press Enter, then save. Customer name is optional. The interface uses a light navy/teal theme. If Streamlit retains a browser dark-mode preference, select Settings → Theme → Light.

The app creates `stockwise.db` automatically. It starts with sample products so you can test the workflows; edit or replace them with your shop's own records. Keep this database file to retain your local data.

## Main sections
- **Home:** a minimal starting screen with only Create Bill and Check Stock shortcuts. Detailed analytics remain in Business Reports; stock warnings remain in Alerts & Setup.
- **Inventory:** add/edit products, costs/prices, stock levels, reorder thresholds and corrections.
- **Sales & Purchases:** bill creation, stock deduction, received purchases, transaction history.
- **Business Reports:** date-filtered revenue trends, best sellers, revenue/COGS/gross profit/net-profit estimate and expenses; current stock health (not date-filtered).
- **Alerts & Setup:** low-stock cards and illustrative SMS/email previews. These are demo previews only; no messages are sent.

## PDF invoice
After completing a sale, use **Download invoice as PDF** to download a formatted A4 invoice based on the saved sale and its line items. It includes invoice number, date, customer, items, quantities, unit prices, subtotal, discount and total. GST/tax details are not invented or included unless separately implemented for your business requirements.

## Alert behaviour
When `stock <= reorder threshold`, the product appears on the Alerts & Setup page. SMS/email preview buttons show the message concept without requiring secrets, accounts or provider credentials. The app does not claim that a message was sent. Real provider integration can be added later.

## Data integrity and limitations
- Sales and stock deductions are committed in one SQLite transaction; insufficient stock is rejected.
- Received purchases increase stock; ordered-only purchases do not.
- Charts use saved transaction data; they are not hardcoded. A chart may be empty/flat until sales are recorded.
- Profit is an estimate and excludes taxes, returns, and some accounting adjustments.
- This is a local SQLite prototype. It has no login, multi-user access control, shared Supabase storage or hosted deployment.
- The application should be tested with realistic shop data before being used for actual business operations.

## Demo smoke test
1. On Home, check that Create Bill opens Sales & Purchases and Check Stock opens Inventory.
2. In Inventory, add a product with opening stock 5 and alert threshold 3.
3. In Sales & Purchases, sell 2 units; stock should reduce to 3.
4. In Alerts & Setup, verify the alert updates; open Business Reports to check stock health.
5. Record a received purchase of 10 units; stock should rise.
6. In Business Reports, confirm revenue trend and best-seller chart change.
7. Complete a sale and download its PDF invoice.
8. In Alerts & Setup, use Preview SMS/email to show the concept; these are not sent.

## Visual refinement
Home has two centered action cards, with native Streamlit buttons and Material icons. The sidebar uses labelled buttons with a highlighted current page. Existing inventory, billing, reports and alert logic remain unchanged. No additional dependency is required.
