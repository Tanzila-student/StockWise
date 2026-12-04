import os, sqlite3, smtplib, ssl, io
from email.message import EmailMessage
from datetime import date, timedelta, datetime
from pathlib import Path
import pandas as pd
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether

ROOT=Path(__file__).parent
DB=ROOT/"stockwise.db"
st.set_page_config(page_title="StockWise | Business Control",page_icon="📦",layout="wide")
st.markdown("""
<style>
.block-container{padding-top:1.2rem;max-width:1500px}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:#F5F7FA;color:#14263B}
[data-testid="stSidebar"]{background:#14263B}
[data-testid="stSidebar"] h2,[data-testid="stSidebar"] p,[data-testid="stSidebar"] label,[data-testid="stSidebar"] small,[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p{color:#F3F7FB !important}
[data-testid="stSidebar"] button{color:#FFFFFF}
.hero{background:linear-gradient(120deg,#14263B,#17675F);padding:24px 28px;border-radius:18px;color:white;margin-bottom:16px}
.hero h1{color:white !important;margin:0;font-size:2.05rem}.hero p{color:#D6E5EF !important;margin:.45rem 0 0}
.small-label{font-size:.8rem;color:#475569;text-transform:uppercase;letter-spacing:.08em;font-weight:700}
div[data-testid="stMetric"]{border:1px solid #DCE4ED;border-radius:14px;padding:14px 16px;background:#FFFFFF;color:#14263B}
[data-testid="stMetric"] [data-testid="stMetricValue"] *{color:#14263B !important}
[data-testid="stMetricLabel"] p{color:#475569 !important}
[data-testid="stMain"] [data-testid="stWidgetLabel"] p,[data-testid="stMain"] [data-testid="stWidgetLabel"] label{color:#14263B !important}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3{color:#14263B}
[data-testid="stMain"] [data-testid="stCaptionContainer"] p{color:#475569}
[data-testid="stMain"] input,[data-testid="stMain"] textarea{color:#14263B !important;background:#FFFFFF !important}
[data-testid="stMain"] [data-baseweb="select"] > div,[data-testid="stMain"] [data-baseweb="input"]{background:#FFFFFF;color:#14263B;border-color:#DCE4ED}
[data-testid="stMain"] button[kind="primary"],[data-testid="stMain"] button[data-testid$="Primary"]{background:#17675F !important;color:#FFFFFF !important;border-color:#17675F !important}
[data-testid="stMain"] button[kind="primary"] p,[data-testid="stMain"] button[data-testid$="Primary"] p{color:#FFFFFF !important}
[data-testid="stMain"] button[kind="secondary"],[data-testid="stMain"] button[data-testid$="Secondary"]{background:#FFFFFF;color:#14263B;border-color:#DCE4ED}
[data-testid="stMain"] button[kind="secondary"] p,[data-testid="stMain"] button[data-testid$="Secondary"] p{color:#14263B}
[data-testid="stMain"] [data-testid="stExpander"]{background:#FFFFFF}
/* Navigation and home presentation only. */
[data-testid="stSidebar"] [data-testid="stSidebarContent"]{padding-left:1rem;padding-right:1rem}
[data-testid="stSidebar"] .sidebar-brand{padding:0.6rem 0.55rem 1.5rem}
[data-testid="stSidebar"] .sidebar-brand h2{font-size:1.55rem;font-weight:750;letter-spacing:-.04em;margin:0;padding:0;color:#FFFFFF!important}
[data-testid="stSidebar"] .sidebar-brand p{font-size:.78rem;line-height:1.4;color:#B5C6D7!important;margin:.35rem 0 0}
[data-testid="stSidebar"] .st-key-navigation button{min-height:48px;border-radius:8px;justify-content:flex-start;padding:.7rem .85rem;gap:.7rem;box-shadow:none;text-align:left}
[data-testid="stSidebar"] .st-key-navigation button[kind="secondary"]{background:transparent!important;border:1px solid transparent!important;color:#E5EDF5!important}
[data-testid="stSidebar"] .st-key-navigation button[kind="secondary"]:hover{background:#233A50!important;border-color:#365069!important}
[data-testid="stSidebar"] .st-key-navigation button[kind="primary"]{background:#17675F!important;border-color:#17675F!important;color:#FFFFFF!important}
[data-testid="stSidebar"] .st-key-navigation button p{font-size:.94rem;line-height:1.35;margin:0;color:inherit!important}
[data-testid="stSidebar"] .st-key-navigation button:focus-visible{outline:2px solid #B9DDD7;outline-offset:2px}
.st-key-home_shell{min-height:calc(100vh - 7rem);display:flex;flex-direction:column;justify-content:center;max-width:850px;margin-inline:auto;padding:1.5rem 0 3rem}
.st-key-home_shell .home-heading{text-align:center;margin:0 0 1.5rem}
.st-key-home_shell .home-heading h1{font-size:clamp(2.25rem,4vw,3.25rem);font-weight:750;letter-spacing:-.045em;margin:0;padding:0;color:#14263B;line-height:1.2}
.st-key-home_shell .home-heading p{font-size:1.06rem;color:#475569;margin:.7rem 0 0}
.st-key-home_bill button,.st-key-home_stock button{min-height:168px;border-radius:14px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1rem;padding:1.25rem;border-width:1px;box-shadow:0 2px 5px #14263b0b}
.st-key-home_bill button p,.st-key-home_stock button p{font-size:1.2rem;font-weight:650;line-height:1.4;margin:0}
.st-key-home_bill button [data-testid="stIconMaterial"],.st-key-home_stock button [data-testid="stIconMaterial"]{font-size:2.35rem;line-height:1.1}
.st-key-home_bill button:hover{filter:brightness(.94)}
.st-key-home_stock button:hover{border-color:#17675F!important;background:#F1F8F7!important}
.st-key-home_bill button:focus-visible,.st-key-home_stock button:focus-visible{outline:3px solid #17675F;outline-offset:3px}
@media(max-width:640px){.st-key-home_shell{min-height:auto;padding:2rem 0}.st-key-home_bill button,.st-key-home_stock button{min-height:130px}.st-key-home_shell .home-heading{margin-bottom:.75rem}}
/* Final alignment: Streamlit may wrap the icon and text in an inner flex row. */
[data-testid="stSidebar"] .st-key-navigation button{justify-content:flex-start!important;text-align:left!important}
[data-testid="stSidebar"] .st-key-navigation button > div{width:100%;justify-content:flex-start!important;text-align:left!important;gap:.65rem}
[data-testid="stSidebar"] .st-key-navigation button [data-testid="stMarkdownContainer"]{text-align:left!important}
[data-testid="stSidebar"] .st-key-navigation button [data-testid="stMarkdownContainer"] p{display:flex;align-items:center;justify-content:flex-start;text-align:left!important;gap:.65rem}
.st-key-home_bill button,.st-key-home_stock button{flex-direction:row;gap:.75rem}
.st-key-home_bill button > div,.st-key-home_stock button > div{justify-content:center;align-items:center;gap:.75rem}
.st-key-home_bill button [data-testid="stMarkdownContainer"] p,.st-key-home_stock button [data-testid="stMarkdownContainer"] p{display:flex;align-items:center;justify-content:center;gap:.75rem}
/* Also cover icons rendered inline instead of as flex siblings. */
.st-key-home_bill button p [data-testid="stIconMaterial"],.st-key-home_stock button p [data-testid="stIconMaterial"]{margin-inline-end:.3rem}
</style>""",unsafe_allow_html=True)

def db():
    c=sqlite3.connect(DB,check_same_thread=False,timeout=10); c.row_factory=sqlite3.Row; c.execute("PRAGMA foreign_keys=ON"); return c
def init():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY,sku TEXT UNIQUE NOT NULL,name TEXT NOT NULL,category TEXT NOT NULL DEFAULT 'General',cost REAL NOT NULL DEFAULT 0,price REAL NOT NULL DEFAULT 0,stock INTEGER NOT NULL DEFAULT 0,reorder INTEGER NOT NULL DEFAULT 5,supplier TEXT DEFAULT '',updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY,name TEXT NOT NULL,phone TEXT DEFAULT '',email TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS sales(id INTEGER PRIMARY KEY,invoice TEXT UNIQUE NOT NULL,customer TEXT DEFAULT '',total REAL NOT NULL,discount REAL DEFAULT 0,sold_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sale_items(id INTEGER PRIMARY KEY,sale_id INTEGER NOT NULL REFERENCES sales(id),product_id INTEGER NOT NULL REFERENCES products(id),product_name TEXT NOT NULL,qty INTEGER NOT NULL,cost REAL NOT NULL,price REAL NOT NULL,line_total REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS purchases(id INTEGER PRIMARY KEY,product_id INTEGER NOT NULL REFERENCES products(id),supplier TEXT DEFAULT '',qty INTEGER NOT NULL,cost REAL NOT NULL,total REAL NOT NULL,status TEXT NOT NULL,purchased_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS expenses(id INTEGER PRIMARY KEY,category TEXT NOT NULL,description TEXT DEFAULT '',amount REAL NOT NULL,spent_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS movements(id INTEGER PRIMARY KEY,product_id INTEGER NOT NULL REFERENCES products(id),kind TEXT NOT NULL,qty INTEGER NOT NULL,note TEXT DEFAULT '',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS alerts(id INTEGER PRIMARY KEY,product_id INTEGER NOT NULL REFERENCES products(id),message TEXT NOT NULL,channel TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        """)
        if c.execute("SELECT COUNT(*) FROM products").fetchone()[0]==0:
            c.execute("INSERT INTO products(sku,name,category,cost,price,stock,reorder,supplier) VALUES('CHO-001','Milk Chocolate','Confectionery',35,50,42,10,'Metro Wholesale')")
            c.execute("INSERT INTO products(sku,name,category,cost,price,stock,reorder,supplier) VALUES('PEN-002','Ballpoint Pen','Stationery',5,10,2,10,'City Distributors')")
            c.execute("INSERT INTO products(sku,name,category,cost,price,stock,reorder,supplier) VALUES('NOTE-003','A5 Notebook','Stationery',28,40,25,8,'City Distributors')")
            for pid,qty in [(1,42),(2,2),(3,25)]: c.execute("INSERT INTO movements(product_id,kind,qty,note) VALUES(?,?,?,?)",(pid,"Opening stock",qty,"Illustrative demo data"))
        c.commit()
init()
def q(sql,args=()):
    with db() as c: return pd.read_sql_query(sql,c,params=args)
def run(sql,args=()):
    with db() as c: cur=c.execute(sql,args); c.commit(); return cur.lastrowid
def rs(x): return f"₹{float(x or 0):,.2f}"
def today(): return date.today().isoformat()
def customer_display(value):
    name=str(value or "").strip()
    return name if name and name.casefold() != "walk-in" else "Not provided"
def saved_options(field, extra=()):
    # Only these known columns are allowed in the query.
    if field not in ("category", "supplier"):
        raise ValueError("Unknown product field")
    values=list(extra)+q(f"SELECT DISTINCT {field} FROM products")[field].tolist()
    if field == "supplier":
        values+=q("SELECT DISTINCT supplier FROM purchases")["supplier"].tolist()
    unique={}
    for value in values:
        if value is not None and str(value).strip():
            value=str(value).strip()
            unique.setdefault(value.casefold(),value)
    return sorted(unique.values(),key=str.casefold)
def choose_saved(widget,label,field,default=None,key=None):
    options=saved_options(field, [default] if default else [])
    index=next((i for i,v in enumerate(options) if default and v.casefold()==str(default).strip().casefold()),None)
    selected=widget.selectbox(label,options,index=index,key=key,accept_new_options=True,
        placeholder="Select or type a new value",help="Type a new value and press Enter. It will be available after saving the record.")
    return str(selected or "").strip()

def cfg(k, default=""):
    # Safe even when .streamlit/secrets.toml does not exist.
    try:
        value = st.secrets.get(k, os.getenv(k, default))
    except Exception:
        value = os.getenv(k, default)
    return value or default

def make_invoice_pdf(invoice, sale, items):
    """Create a downloadable, print-ready A4 invoice PDF from saved sale data."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, rightMargin=42, leftMargin=42,
        topMargin=38, bottomMargin=38, title=f"Invoice {invoice}",
        author="StockWise"
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Brand", parent=styles["Title"], fontSize=23,
                              leading=27, textColor=colors.HexColor("#12664f"),
                              spaceAfter=4))
    styles.add(ParagraphStyle(name="MutedSmall", parent=styles["Normal"], fontSize=8,
                              leading=11, textColor=colors.HexColor("#64748b")))
    styles.add(ParagraphStyle(name="Right", parent=styles["Normal"], alignment=TA_RIGHT))
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading2"], fontSize=11,
                              textColor=colors.HexColor("#17324d"), spaceBefore=12,
                              spaceAfter=6))
    story = [
        Paragraph("StockWise", styles["Brand"]),
        Paragraph("INVOICE · DIGITAL INVENTORY & SALES", styles["MutedSmall"]),
        Spacer(1, 18)
    ]
    info = [
        [Paragraph("<b>INVOICE</b>", styles["Heading2"]),
         Paragraph(f"<b>{invoice}</b>", styles["Right"])],
        [Paragraph("Invoice date", styles["Normal"]),
         Paragraph(str(sale.get("sold_at", "")), styles["Right"])],
        [Paragraph("Customer", styles["Normal"]),
         Paragraph(customer_display(sale.get("customer")), styles["Right"])],
    ]
    info_table = Table(info, colWidths=[240, 260])
    info_table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#eef7f3")),
        ("BOX",(0,0),(-1,-1),0.6,colors.HexColor("#d9e5e1")),
        ("INNERGRID",(0,0),(-1,-1),0.3,colors.HexColor("#e5ece9")),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ("LEFTPADDING",(0,0),(-1,-1),9),("RIGHTPADDING",(0,0),(-1,-1),9),
        ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
    ]))
    story += [info_table, Spacer(1, 20), Paragraph("Items purchased", styles["Section"])]
    rows = [["Item", "Qty", "Unit price", "Line total"]]
    for _, item in items.iterrows():
        rows.append([
            Paragraph(str(item["product_name"]), styles["Normal"]),
            str(int(item["qty"])),
            f"Rs. {float(item['price']):,.2f}",
            f"Rs. {float(item['line_total']):,.2f}",
        ])
    item_table = Table(rows, colWidths=[270, 45, 90, 95], repeatRows=1)
    item_table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#17324d")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
        ("ALIGN",(1,1),(-1,-1),"RIGHT"),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("GRID",(0,0),(-1,-1),0.35,colors.HexColor("#dbe4eb")),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f7fafc")]),
        ("LEFTPADDING",(0,0),(-1,-1),8),("RIGHTPADDING",(0,0),(-1,-1),8),
        ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
    ]))
    story += [item_table, Spacer(1, 14)]
    subtotal = float(sale.get("total",0)) + float(sale.get("discount",0))
    totals = [
        ["Subtotal", f"Rs. {subtotal:,.2f}"],
        ["Discount", f"- Rs. {float(sale.get('discount',0)):,.2f}"],
        ["TOTAL DUE", f"Rs. {float(sale.get('total',0)):,.2f}"],
    ]
    total_table=Table(totals,colWidths=[400,100],hAlign="RIGHT")
    total_table.setStyle(TableStyle([
        ("ALIGN",(1,0),(1,-1),"RIGHT"),
        ("FONTNAME",(0,2),(-1,2),"Helvetica-Bold"),
        ("FONTSIZE",(0,2),(-1,2),12),
        ("TEXTCOLOR",(0,2),(-1,2),colors.HexColor("#12664f")),
        ("LINEABOVE",(0,2),(-1,2),1,colors.HexColor("#12664f")),
        ("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6),
    ]))
    story += [total_table, Spacer(1, 34),
              Paragraph("Appreciating your partnership", ParagraphStyle(name="Thanks", parent=styles["Normal"], fontSize=12, leading=16, textColor=colors.HexColor("#12664f"))),
              Spacer(1, 5),
              Paragraph("Every purchase matters to us. We’re committed to offering honest value and service you can rely on. Please retain this invoice for your records.", styles["MutedSmall"])]
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def send_email(subject,body):
    host=cfg("SMTP_HOST"); port=int(cfg("SMTP_PORT","587")); user=cfg("SMTP_USER"); password=cfg("SMTP_PASSWORD")
    sender=cfg("ALERT_FROM",user); recipient=cfg("ALERT_EMAIL","4mn25cse101@gmail.com")
    if not all([host,user,password,sender,recipient]): return False,"Email not sent: SMTP credentials are not configured. See README."
    msg=EmailMessage(); msg["Subject"]=subject; msg["From"]=sender; msg["To"]=recipient; msg.set_content(body)
    try:
        with smtplib.SMTP(host,port,timeout=12) as s:
            s.starttls(context=ssl.create_default_context()); s.login(user,password); s.send_message(msg)
        return True,f"Email sent to {recipient}"
    except Exception as e: return False,f"Email failed: {e}"
def send_sms(body):
    sid=cfg("TWILIO_ACCOUNT_SID"); token=cfg("TWILIO_AUTH_TOKEN"); sender=cfg("TWILIO_FROM"); recipient=cfg("ALERT_PHONE","9035314389")
    if not all([sid,token,sender,recipient]): return False,"SMS not sent: Twilio credentials and a verified/supported sender are not configured. See README."
    try:
        from twilio.rest import Client
        result=Client(sid,token).messages.create(body=body,from_=sender,to=recipient)
        return True,f"SMS submitted to provider (SID {result.sid})"
    except Exception as e: return False,f"SMS failed: {e}"
def record_alert(pid,msg,channel,status):
    run("INSERT INTO alerts(product_id,message,channel,status) VALUES(?,?,?,?)",(int(pid),msg,channel,status))

def open_page(destination):
    st.session_state["page_nav"]=destination

navigation=[("Home",":material/home:"),("Inventory",":material/inventory_2:"),
            ("Sales & Purchases",":material/receipt_long:"),("Business Reports",":material/assessment:"),
            ("Alerts & Setup",":material/notifications:")]
if st.session_state.get("page_nav") not in [label for label,_ in navigation]:
    st.session_state["page_nav"]="Home"
page=st.session_state["page_nav"]
with st.sidebar:
    st.markdown('<div class="sidebar-brand"><h2>StockWise</h2><p>Smart Retail Operations</p></div>',unsafe_allow_html=True)
    with st.container(key="navigation"):
        for i,(label,icon) in enumerate(navigation):
            st.button(label,icon=icon,type="primary" if page==label else "secondary",
                      use_container_width=True,key=f"nav_{i}",on_click=open_page,args=(label,))

p=q("SELECT * FROM products ORDER BY name")
low=p[p.stock<=p.reorder] if len(p) else p
sales=q("SELECT * FROM sales")
revenue=float(sales.total.sum()) if len(sales) else 0
cogs=float(q("SELECT COALESCE(SUM(qty*cost),0) v FROM sale_items").iloc[0].v)
expenses=float(q("SELECT COALESCE(SUM(amount),0) v FROM expenses").iloc[0].v)
if page=="Home":
    with st.container(key="home_shell"):
        st.markdown('<div class="home-heading"><h1>StockWise</h1><p>Manage your store</p></div>',unsafe_allow_html=True)
        a,b=st.columns(2,gap="medium")
        a.button("Create Bill",icon=":material/receipt_long:",type="primary",use_container_width=True,
                 on_click=open_page,args=("Sales & Purchases",),key="home_bill")
        b.button("Check Stock",icon=":material/inventory_2:",use_container_width=True,
                 on_click=open_page,args=("Inventory",),key="home_stock")
elif page=="Inventory":
    st.title("Inventory"); st.caption("Keep stock accurate and know what needs replenishing.")
    with st.expander("＋ Add product",expanded=False):
        with st.form("newp",clear_on_submit=True):
            a,b,c=st.columns(3); sku=a.text_input("SKU *"); name=b.text_input("Product name *"); cat=choose_saved(c,"Category","category",default="General",key="new_category") or "General"
            a,b,c,d=st.columns(4); cost=a.number_input("Purchase cost ₹",min_value=0.0,step=1.0); price=b.number_input("Selling price ₹",min_value=0.0,step=1.0); stock=c.number_input("Opening stock",min_value=0,step=1); reorder=d.number_input("Alert me at quantity",min_value=0,value=5,step=1)
            supplier=choose_saved(st,"Preferred supplier","supplier",key="new_supplier")
            if st.form_submit_button("Save product",type="primary"):
                if not sku.strip() or not name.strip(): st.error("SKU and product name are required.")
                else:
                    try:
                        pid=run("INSERT INTO products(sku,name,category,cost,price,stock,reorder,supplier) VALUES(?,?,?,?,?,?,?,?)",(sku.strip(),name.strip(),cat,cost,price,int(stock),int(reorder),supplier))
                    except Exception as e:
                        # Correct number of fields in the insert below if validation surfaces an error.
                        st.error(f"Could not save product: {e}")
                    else: st.success("Product saved."); st.rerun()
    p=q("SELECT * FROM products ORDER BY name")
    search=st.text_input("Search product or SKU")
    if search: p=p[p.apply(lambda r:search.lower() in str(r).lower(),axis=1)]
    if not p.empty:
        st.dataframe(p[["sku","name","category","cost","price","stock","reorder","supplier"]].rename(columns={"sku":"SKU","name":"Product","category":"Category","cost":"Cost ₹","price":"Sell ₹","stock":"In stock","reorder":"Alert at","supplier":"Supplier"}),hide_index=True,use_container_width=True)
        opts={f"{r['name']} ({r['sku']})":int(r.id) for _,r in p.iterrows()}
        label=st.selectbox("Edit selected product",list(opts)); pid=opts[label]; r=p[p.id==pid].iloc[0]
        with st.form("editp"):
            a,b,c=st.columns(3); nm=a.text_input("Name",r["name"]); pr=b.number_input("Selling price ₹",min_value=0.0,value=float(r.price)); co=c.number_input("Cost ₹",min_value=0.0,value=float(r.cost))
            a,b,c=st.columns(3); re=a.number_input("Reorder threshold",min_value=0,value=int(r.reorder)); su=choose_saved(b,"Supplier","supplier",default=r.supplier,key=f"edit_supplier_{pid}"); ca=choose_saved(c,"Category","category",default=r.category,key=f"edit_category_{pid}") or "General"
            if st.form_submit_button("Update details"):
                run("UPDATE products SET name=?,price=?,cost=?,reorder=?,supplier=?,category=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",(nm,pr,co,int(re),su,ca,pid)); st.success("Updated."); st.rerun()
        with st.expander("Adjust stock for a counted correction"):
            delta=st.number_input("Change quantity (+ or −)",value=0,step=1); note=st.text_input("Reason",value="Physical stock count")
            if st.button("Apply adjustment"):
                if int(r.stock)+int(delta)<0: st.error("Stock cannot become negative.")
                elif delta==0: st.info("Enter a non-zero adjustment.")
                else:
                    run("UPDATE products SET stock=stock+? WHERE id=?",(int(delta),pid)); run("INSERT INTO movements(product_id,kind,qty,note) VALUES(?,?,?,?)",(pid,"Adjustment",int(delta),note)); st.success("Stock updated."); st.rerun()
elif page=="Sales & Purchases":
    st.title("Sales & Purchases"); st.caption("One place to record money in and stock in.")
    tab1,tab2,tab3=st.tabs(["Create bill","Receive purchase","Transaction history"])
    p=q("SELECT * FROM products ORDER BY name")
    with tab1:
        if p.empty: st.info("Add a product in Inventory first.")
        else:
            with st.form("bill"):
                customer=st.text_input("Customer name (optional)",placeholder="Enter customer name")
                cart=[]
                for _,r in p.iterrows():
                    a,b,c=st.columns([3,1,1]); a.write(f"**{r['name']}** · {r.sku}"); b.write(f"{rs(r.price)} · stock {int(r.stock)}"); qty=c.number_input("Qty",min_value=0,max_value=int(r.stock),value=0,key=f"qty{r.id}")
                    if qty: cart.append((r,int(qty)))
                discount=st.number_input("Discount ₹",min_value=0.0,value=0.0,step=1.0)
                subtotal=sum(float(r.price)*qty for r,qty in cart)
                st.write(f"Subtotal **{rs(subtotal)}** · Payable **{rs(max(0,subtotal-discount))}**")
                submit=st.form_submit_button("Complete sale",type="primary")
            if submit:
                if not cart: st.error("Add at least one item.")
                elif discount>subtotal: st.error("Discount cannot exceed subtotal.")
                else:
                    c=db()
                    try:
                        c.execute("BEGIN IMMEDIATE")
                        invoice="SW-"+datetime.now().strftime("%y%m%d-%H%M%S-%f")
                        cur=c.execute("INSERT INTO sales(invoice,customer,total,discount,sold_at) VALUES(?,?,?,?,?)",(invoice,customer.strip(),subtotal-discount,discount,today()))
                        for r,qty in cart:
                            fresh=c.execute("SELECT * FROM products WHERE id=?",(int(r.id),)).fetchone()
                            if fresh["stock"]<qty: raise ValueError(f"Insufficient stock for {fresh['name']}")
                            c.execute("UPDATE products SET stock=stock-? WHERE id=?",(qty,int(r.id)))
                            c.execute("INSERT INTO sale_items(sale_id,product_id,product_name,qty,cost,price,line_total) VALUES(?,?,?,?,?,?,?)",(cur.lastrowid,int(r.id),fresh["name"],qty,fresh["cost"],fresh["price"],qty*fresh["price"]))
                            c.execute("INSERT INTO movements(product_id,kind,qty,note) VALUES(?,?,?,?)",(int(r.id),"Sale",-qty,f"Invoice {invoice}"))
                        c.commit(); st.success(f"Sale saved · Invoice {invoice} · Total {rs(subtotal-discount)}")
                        st.session_state["last_invoice"]=invoice
                    except Exception as e: c.rollback(); st.error(f"Sale not saved: {e}")
                    finally: c.close()
            if st.session_state.get("last_invoice"):
                inv=st.session_state["last_invoice"]; sale=q("SELECT * FROM sales WHERE invoice=?",(inv,))
                if len(sale):
                    st.subheader(f"Invoice {inv}")
                    sale_row=sale.iloc[0].to_dict()
                    invoice_items=q("SELECT product_name,qty,price,line_total FROM sale_items WHERE sale_id=?",(int(sale.iloc[0].id),))
                    st.dataframe(invoice_items.rename(columns={"product_name":"Product","qty":"Quantity","price":"Unit price","line_total":"Line total"}),hide_index=True,use_container_width=True)
                    st.write("**Total:** "+rs(sale.iloc[0].total))
                    pdf_bytes=make_invoice_pdf(inv,sale_row,invoice_items)
                    st.download_button(
                        "⬇ Download invoice as PDF",
                        data=pdf_bytes,
                        file_name=f"{inv}.pdf",
                        mime="application/pdf",
                        type="primary"
                    )
                    st.caption("PDF is generated from the saved invoice and can be printed or shared.")
    with tab2:
        p=q("SELECT * FROM products ORDER BY name")
        if len(p):
            with st.form("purchase"):
                opts={f"{r['name']} · stock {r.stock}":int(r.id) for _,r in p.iterrows()}
                label=st.selectbox("Product",list(opts)); r=p[p.id==opts[label]].iloc[0]
                a,b,c=st.columns(3); qty=a.number_input("Quantity received",min_value=1,value=1,step=1); cost=b.number_input("Unit purchase cost ₹",min_value=0.0,value=float(r.cost)); supplier=c.text_input("Supplier",value=r.supplier or "")
                status=st.radio("Stock status",["Received into shop","Ordered only (do not change stock)"],horizontal=True)
                go=st.form_submit_button("Save purchase",type="primary")
            if go:
                c=db()
                try:
                    c.execute("BEGIN IMMEDIATE"); received=status=="Received into shop"
                    c.execute("INSERT INTO purchases(product_id,supplier,qty,cost,total,status,purchased_at) VALUES(?,?,?,?,?,?,?)",(int(r.id),supplier,int(qty),cost,qty*cost,"Received" if received else "Ordered",today()))
                    if received:
                        c.execute("UPDATE products SET stock=stock+?,cost=?,supplier=? WHERE id=?",(int(qty),cost,supplier,int(r.id)))
                        c.execute("INSERT INTO movements(product_id,kind,qty,note) VALUES(?,?,?,?)",(int(r.id),"Purchase",int(qty),f"Received from {supplier}"))
                    c.commit(); st.success("Purchase saved."); st.rerun()
                except Exception as e: c.rollback(); st.error(str(e))
                finally: c.close()
    with tab3:
        st.subheader("Recent sales"); st.dataframe(q("SELECT invoice,sold_at,CASE WHEN TRIM(COALESCE(customer,''))='' OR LOWER(TRIM(customer))='walk-in' THEN 'Not provided' ELSE customer END AS customer,total,discount FROM sales ORDER BY id DESC LIMIT 50"),hide_index=True,use_container_width=True)
        st.subheader("Purchase history"); st.dataframe(q("SELECT purchased_at,supplier,product_id,qty,cost,total,status FROM purchases ORDER BY id DESC LIMIT 50"),hide_index=True,use_container_width=True)
elif page=="Business Reports":
    st.title("Business Reports"); st.caption("Trends based on saved transactions, not hardcoded chart data.")
    start=st.date_input("From date",value=date.today()-timedelta(days=29)); end=st.date_input("To date",value=date.today())
    if start>end: st.error("Start date must be on or before end date.")
    else:
        s=q("SELECT * FROM sales WHERE sold_at BETWEEN ? AND ?",(start.isoformat(),end.isoformat()))
        revenue=float(s.total.sum()) if len(s) else 0
        cogs=float(q("SELECT COALESCE(SUM(i.qty*i.cost),0) v FROM sale_items i JOIN sales s ON s.id=i.sale_id WHERE s.sold_at BETWEEN ? AND ?",(start.isoformat(),end.isoformat())).iloc[0].v)
        exp=float(q("SELECT COALESCE(SUM(amount),0) v FROM expenses WHERE spent_at BETWEEN ? AND ?",(start.isoformat(),end.isoformat())).iloc[0].v)
        a,b,c,d=st.columns(4); a.metric("Revenue",rs(revenue)); b.metric("Cost of goods sold",rs(cogs)); c.metric("Gross profit",rs(revenue-cogs)); d.metric("Estimated net profit",rs(revenue-cogs-exp))
        st.subheader("Revenue trend")
        daily=q("SELECT sold_at date,SUM(total) revenue FROM sales WHERE sold_at BETWEEN ? AND ? GROUP BY sold_at ORDER BY sold_at",(start.isoformat(),end.isoformat()))
        # Fill calendar gaps with zeroes so trend line shows quiet days accurately.
        idx=pd.date_range(start=start,end=end,freq="D").strftime("%Y-%m-%d")
        series=daily.set_index("date")["revenue"].reindex(idx,fill_value=0) if len(daily) else pd.Series(0,index=idx,name="revenue")
        st.line_chart(series,use_container_width=True)
        st.subheader("Best-selling products")
        best=q("SELECT i.product_name Product,SUM(i.qty) Units,SUM(i.line_total) 'Sales before discount',SUM(i.qty*(i.price-i.cost)) 'Margin before discount' FROM sale_items i JOIN sales s ON s.id=i.sale_id WHERE s.sold_at BETWEEN ? AND ? GROUP BY i.product_id,i.product_name ORDER BY Units DESC",(start.isoformat(),end.isoformat()))
        if len(best): st.bar_chart(best.set_index("Product")["Units"],use_container_width=True); st.dataframe(best,hide_index=True,use_container_width=True); st.caption("Product-level sales and margins are shown before bill-level discounts. The revenue and profit totals above include discounts.")
        else: st.info("No sales in this period. Complete a bill to generate real trend data.")
        st.caption("Net profit estimate excludes taxes, returns and other accounting adjustments.")
    st.subheader("Stock health")
    st.caption("Current inventory snapshot — independent of the sales report date range.")
    stock_now=q("SELECT name,sku,stock,reorder FROM products ORDER BY stock,name")
    if stock_now.empty:
        st.info("No products to analyse yet.")
    else:
        stock_now["Status"]=stock_now.apply(lambda r: "Out of stock" if r.stock==0 else ("Low stock" if r.stock<=r.reorder else "In stock"),axis=1)
        a,b,c=st.columns(3)
        a.metric("In stock",int((stock_now.Status=="In stock").sum()))
        b.metric("Low stock",int((stock_now.Status=="Low stock").sum()))
        c.metric("Out of stock",int((stock_now.Status=="Out of stock").sum()))
        chart=stock_now.assign(Product=stock_now.name+" ("+stock_now.sku+")").set_index("Product")[["stock"]].rename(columns={"stock":"Available units"})
        st.bar_chart(chart,use_container_width=True)
        st.dataframe(stock_now.rename(columns={"name":"Product","sku":"SKU","stock":"Available units","reorder":"Reorder threshold"}),hide_index=True,use_container_width=True)
    st.subheader("Record an expense")
    with st.form("expense"):
        a,b,c=st.columns(3); cat=a.selectbox("Expense category",["Rent","Utilities","Transport","Packaging","Salary","Maintenance","Other"]); amount=b.number_input("Amount ₹",min_value=0.01,step=10.0); spent=c.date_input("Date",value=date.today())
        desc=st.text_input("Description")
        if st.form_submit_button("Save expense",type="primary"):
            run("INSERT INTO expenses(category,description,amount,spent_at) VALUES(?,?,?,?)",(cat,desc,amount,spent.isoformat())); st.success("Expense saved."); st.rerun()
    st.dataframe(q("SELECT spent_at,category,description,amount FROM expenses ORDER BY id DESC LIMIT 30"),hide_index=True,use_container_width=True)
elif page=="Alerts & Setup":
    st.title("Alerts & Notifications")
    st.caption("Low-stock monitoring and notification preview. This prototype does not send real SMS or email.")
    st.info("Demo mode: alerts are generated from saved stock quantities. Notification previews are illustrative only; no message is sent.")
    products=q("SELECT * FROM products WHERE stock<=reorder ORDER BY stock,name")
    if products.empty:
        st.success("No products are below their restock threshold.")
    else:
        st.subheader("Restock now")
        for _,r in products.iterrows():
            msg=f"StockWise alert: {r['name']} (SKU {r['sku']}) has only {int(r['stock'])} unit(s) left. Restock threshold: {int(r['reorder'])}. Preferred supplier: {r['supplier'] or 'not set'}."
            with st.container(border=True):
                a,b=st.columns([3,1])
                a.markdown(f"**{r['name']}** · SKU `{r['sku']}`")
                a.write(f"Only **{int(r['stock'])}** unit(s) left · alert threshold {int(r['reorder'])}")
                a.caption(f"Suggested supplier: {r['supplier'] or 'Add a preferred supplier in Inventory'}")
                b.warning("RESTOCK")
                st.caption("Notification preview")
                st.code(msg,language=None)
                c1,c2=st.columns(2)
                if c1.button("Preview SMS",key=f"preview_sms_{int(r.id)}"):
                    st.session_state[f"show_sms_{int(r.id)}"]=True
                if c2.button("Preview email",key=f"preview_email_{int(r.id)}"):
                    st.session_state[f"show_email_{int(r.id)}"]=True
                if st.session_state.get(f"show_sms_{int(r.id)}"):
                    st.info("SMS DEMO PREVIEW — Not sent. Configure an SMS provider in a future production version.")
                if st.session_state.get(f"show_email_{int(r.id)}"):
                    st.info("EMAIL DEMO PREVIEW — Not sent. Configure an email provider in a future production version.")
    st.subheader("Notification history")
    hist=q("SELECT created_at,kind,qty,note FROM movements WHERE kind IN ('Sale','Purchase','Adjustment') ORDER BY id DESC LIMIT 10")
    if hist.empty: st.caption("Stock activity will appear here as you record sales and purchases.")
    else: st.dataframe(hist,hide_index=True,use_container_width=True)
    st.caption("Production upgrade path: scheduled low-stock checks, opt-in recipient settings, provider credentials stored securely, delivery status and retry handling.")
if page!="Home":
    st.markdown("---")
    st.caption("StockWise · Digital Inventory & Sales Management")
