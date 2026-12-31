"""
Synthetic data for a fictional multi-category retailer ("Brightwell Retail").
Every name, code and number is made up. Nothing here comes from a real company.

Usage:  python generate_data.py [output_folder]     (needs pandas, numpy)
A fixed seed means the same files come out every run.
Data covers 1 Apr 2023 to 31 Dec 2025: FY 2023-24 and FY 2024-25 in full, plus FY 2025-26 to date
(Indian financial year, April to March). Currency is INR.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
START, END = pd.Timestamp("2023-04-01"), pd.Timestamp("2025-12-31")
ANCHOR = pd.Timestamp("2024-01-01")   # product launches are spread around this date
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(SEED)

# ---------- dimensions ----------
vendors = pd.DataFrame([
    # id, name, country, state, tier, terms, base promised lead days
    ("V01", "Aurora Textiles", "India", "Tamil Nadu", "A", 45, 18),
    ("V02", "Kestrel Apparel Works", "India", "Karnataka", "A", 45, 21),
    ("V03", "Meridian Garments", "India", "Maharashtra", "A", 60, 20),   # on-time slides in 2025
    ("V04", "Lotus Footwear Co", "India", "Uttar Pradesh", "B", 30, 25),
    ("V05", "Pinecrest Leather", "India", "West Bengal", "B", 30, 28),
    ("V06", "Harbor Home Goods", "India", "Gujarat", "A", 60, 24),
    ("V07", "Sunvale Housewares", "India", "Rajasthan", "B", 45, 22),      # delivers on time, fails lab tests
    ("V08", "Orion Accessories", "India", "Delhi", "B", 30, 15),
    ("V09", "Bluefin Sportswear", "Vietnam", "Ho Chi Minh City", "A", 60, 35),
    ("V10", "Cedar & Stone Living", "India", "Kerala", "C", 30, 26),
    ("V11", "Jadeview Bags", "China", "Guangdong", "B", 60, 38),
    ("V12", "Maple Kids Wear", "India", "Punjab", "C", 30, 19),
    ("V13", "Silverline Footwear", "Bangladesh", "Dhaka", "B", 45, 32),
    ("V14", "Nimbus Home Textiles", "India", "Tamil Nadu", "C", 30, 23),
], columns=["VendorID", "VendorName", "Country", "State", "VendorTier", "PaymentTermsDays", "PromisedLeadDays"])
vendors["OnboardedDate"] = pd.to_datetime("2019-01-01") + pd.to_timedelta(rng.integers(0, 1800, len(vendors)), unit="D")

warehouses = pd.DataFrame([
    ("W1", "Northgate DC", "North", "Gurugram"),
    ("W2", "Southport DC", "South", "Chennai"),
    ("W3", "Eastfield DC", "East", "Kolkata"),
    ("W4", "Westbay DC", "West", "Pune"),
], columns=["WarehouseID", "WarehouseName", "Region", "City"])
labs = pd.DataFrame([("L1", "Apex Quality Labs", "Bengaluru"), ("L2", "Verity Test House", "Mumbai")],
                    columns=["LabID", "LabName", "City"])

# category -> subcategories, vendor pool, price band (MRP), cost ratio, annual weekly-demand scale
CATS = {
    "Clothing":    (["T-Shirts", "Shirts", "Jeans", "Dresses", "Jackets", "Kurtas"], ["V01", "V02", "V03", "V09"], (499, 3499), 0.42, 1.0),
    "Footwear":    (["Sneakers", "Sandals", "Formal Shoes", "Slippers"], ["V04", "V05", "V13"], (699, 4999), 0.45, 0.8),
    "Accessories": (["Bags", "Belts", "Wallets", "Scarves", "Watches"], ["V08", "V11", "V05"], (299, 2999), 0.38, 0.9),
    "Home":        (["Bedding", "Cookware", "Storage", "Decor", "Towels"], ["V06", "V07", "V10", "V14"], (399, 3999), 0.48, 0.7),
    "Kids":        (["Tops", "Bottoms", "Sleepwear", "School Shoes"], ["V12", "V02", "V13"], (299, 1799), 0.40, 0.8),
}
# monthly demand multiplier per category (Jan..Dec)
SEASON = {
    "Clothing":    [1.15, 0.9, 0.85, 0.8, 0.8, 0.85, 0.85, 0.95, 1.0, 1.25, 1.35, 1.3],
    "Footwear":    [0.9, 0.9, 1.0, 1.0, 1.05, 1.1, 1.0, 0.95, 1.0, 1.2, 1.25, 1.1],
    "Accessories": [0.85, 0.9, 0.9, 0.9, 0.95, 0.9, 0.9, 0.95, 1.0, 1.2, 1.4, 1.4],
    "Home":        [0.8, 0.85, 0.9, 0.9, 0.85, 0.85, 0.9, 1.0, 1.1, 1.4, 1.45, 1.0],
    "Kids":        [0.8, 0.85, 1.1, 1.3, 1.1, 0.9, 0.85, 0.9, 0.9, 1.1, 1.2, 1.2],
}
GENDER = {"Clothing": ["Men", "Women", "Unisex"], "Footwear": ["Men", "Women", "Unisex"],
          "Accessories": ["Men", "Women", "Unisex"], "Home": ["Unisex"], "Kids": ["Boys", "Girls", "Unisex"]}

rows = []
n = 1
for cat, (subs, pool, (lo, hi), cost_ratio, _) in CATS.items():
    count = {"Clothing": 90, "Footwear": 60, "Accessories": 50, "Home": 60, "Kids": 40}[cat]
    for _ in range(count):
        mrp = int(round(rng.uniform(lo, hi) / 10) * 10 - 1)
        rows.append((f"SKU{n:04d}", cat, str(rng.choice(subs)), str(rng.choice(GENDER[cat])), mrp,
                     round(mrp * cost_ratio * rng.uniform(0.9, 1.1), 2), str(rng.choice(pool)),
                     ANCHOR + pd.Timedelta(days=int(rng.integers(-400, 500)))))
        n += 1
products = pd.DataFrame(rows, columns=["SKU", "Category", "SubCategory", "Gender", "MRP", "UnitCost", "PrimaryVendorID", "LaunchDate"])
products["ProductName"] = products["SubCategory"] + " " + products["SKU"].str[-4:]
products.loc[products.LaunchDate > END - pd.Timedelta(days=120), "LaunchDate"] = ANCHOR
# launch dates after start only for a few SKUs; keep the rest launched
products["LaunchDate"] = products["LaunchDate"].clip(upper=pd.Timestamp("2025-03-01"))

# ---------- vendor behaviour ----------
def on_time_prob(v, date):
    base = {"A": 0.92, "B": 0.84, "C": 0.76}[vendors.set_index("VendorID").loc[v, "VendorTier"]]
    if v == "V03":   # slides from ~90% to ~65% across 2025
        if date >= pd.Timestamp("2025-01-01"):
            base = 0.90 - 0.25 * min(1, (date - pd.Timestamp("2025-01-01")).days / 330)
        else:
            base = 0.90
    if v == "V07":
        base = 0.95
    return base

LAB_FAIL = {v: 0.05 for v in vendors.VendorID}
LAB_FAIL.update({"V07": 0.24, "V11": 0.12, "V04": 0.09, "V12": 0.08})

# ---------- simulate stock, orders, receipts, sales ----------
dates = pd.date_range(START, END, freq="D")
weeks = pd.date_range(START, END, freq="W-SUN")
vend_lead = vendors.set_index("VendorID")["PromisedLeadDays"].to_dict()

# each SKU is stocked in 2-4 warehouses
pairs = []
for sku in products.SKU:
    for w in rng.choice(warehouses.WarehouseID, size=int(rng.integers(2, 5)), replace=False):
        pairs.append((sku, w))

prod = products.set_index("SKU")
sales_rows, inv_rows, po_rows, gr_rows = [], [], [], []
po_counter, gr_counter = 1, 1
slow_skus = set(rng.choice(products.SKU, 14, replace=False))      # overstocked slow movers
stockout_prone = set(rng.choice(sorted(set(products.SKU) - slow_skus), 60, replace=False))   # fast sellers bought tight

wk_index = {d: i for i, d in enumerate(weeks)}
for sku, wh in pairs:
    cat = prod.at[sku, "Category"]
    vid = prod.at[sku, "PrimaryVendorID"]
    mrp = prod.at[sku, "MRP"]
    cost = prod.at[sku, "UnitCost"]
    launch = prod.at[sku, "LaunchDate"]
    wh_w = {"W1": 1.1, "W2": 1.0, "W3": 0.75, "W4": 1.15}[wh]
    base = rng.gamma(2.0, 2.2) * CATS[cat][4] * wh_w            # average units per week
    if sku in slow_skus:
        base *= 0.15
    on_hand = int(base * rng.uniform(12, 18))
    on_order = []                                               # (arrival_date, qty)
    promised_lead = vend_lead[vid]
    for wk_end in weeks:
        wk_days = pd.date_range(wk_end - pd.Timedelta(days=6), wk_end)
        wk_sold = 0
        for d in wk_days:
            if d < launch or d < START:
                continue
            lam = base / 7 * SEASON[cat][d.month - 1] * (1.15 if d.dayofweek >= 5 else 0.95)
            u = int(rng.poisson(lam))
            if sku in stockout_prone and on_hand < u:
                u = on_hand
            u = min(u, on_hand)
            if u > 0:
                disc = float(np.clip(rng.normal(0.10 if d.month not in (1, 7, 11) else 0.22, 0.06), 0, 0.5))
                sales_rows.append((d, sku, wh, u, round(u * mrp * (1 - disc) / 1.12, 2)))
                on_hand -= u
                wk_sold += u
        # receipts arriving this week
        arrived = [q for q in on_order if q[0] <= wk_end]
        on_order = [q for q in on_order if q[0] > wk_end]
        for arr_date, qty, poline in arrived:
            on_hand += qty
        inv_rows.append((wk_end, sku, wh, on_hand))
        # reorder logic
        pipeline = sum(q[1] for q in on_order)
        # fashion and home retail carry deep stock: size and colour ranges, store display,
        # and seasonal buys mean roughly 3-4 months of stock on hand is normal
        target_cover_weeks = 8 if sku not in slow_skus else 20
        safety_weeks = 9
        if sku in stockout_prone:
            target_cover_weeks, safety_weeks = 2.5, 1.5
        reorder_point = base * SEASON[cat][wk_end.month - 1] * (promised_lead / 7 + safety_weeks)
        if (on_hand + pipeline) < reorder_point and wk_end < END - pd.Timedelta(days=7) and wk_end >= launch - pd.Timedelta(days=14):
            qty = int(max(10, round(base * SEASON[cat][wk_end.month - 1] * target_cover_weeks * rng.uniform(1.0, 1.4), -1)))
            po_date = wk_end - pd.Timedelta(days=int(rng.integers(0, 6)))
            promised = po_date + pd.Timedelta(days=promised_lead)
            ontime = rng.random() < on_time_prob(vid, po_date)
            if ontime:
                delay = -int(rng.integers(0, 5))
            else:
                delay = int(rng.integers(2, 20)) + (int(rng.integers(5, 30)) if vid == "V03" and po_date >= pd.Timestamp("2025-06-01") else 0)
            first_rcpt = promised + pd.Timedelta(days=delay)
            poid = f"PO{po_counter:06d}"
            po_counter += 1
            # partial receipts: 15% of lines arrive in two parts, a few never complete
            parts = [(first_rcpt, qty)]
            if rng.random() < 0.15:
                q1 = int(qty * rng.uniform(0.5, 0.8))
                parts = [(first_rcpt, q1), (first_rcpt + pd.Timedelta(days=int(rng.integers(7, 25))), qty - q1)]
                if rng.random() < 0.15:     # short-shipped: remainder never arrives
                    parts = parts[:1]
            po_rows.append((poid, poid + "-1", po_date, promised, vid, sku, wh, qty, cost,
                            "Open"))   # status fixed later
            for k, (rd, rq) in enumerate(parts):
                rejected = int(rq * rng.uniform(0, 0.06)) if rng.random() < 0.35 else 0
                if vid == "V07":
                    rejected = int(rq * rng.uniform(0.03, 0.12))
                if rd <= END:
                    gr_rows.append((f"GRN{gr_counter:06d}", poid + "-1", rd, rq, rejected))
                    gr_counter += 1
                on_order.append((rd + pd.Timedelta(days=int(rng.integers(0, 2))), rq - rejected, poid))

sales = pd.DataFrame(sales_rows, columns=["Date", "SKU", "WarehouseID", "UnitsSold", "NetSales"])
inventory = pd.DataFrame(inv_rows, columns=["SnapshotDate", "SKU", "WarehouseID", "OnHandQty"])
pos = pd.DataFrame(po_rows, columns=["PONumber", "POLineID", "PODate", "PromisedDate", "VendorID", "SKU", "WarehouseID",
                                      "OrderedQty", "UnitCost", "Status"])
grn = pd.DataFrame(gr_rows, columns=["GRNID", "POLineID", "ReceiptDate", "ReceivedQty", "RejectedQty"])

recv = grn.groupby("POLineID")["ReceivedQty"].sum()
pos["Received"] = pos.POLineID.map(recv).fillna(0)
pos["Status"] = np.where(pos.Received >= pos.OrderedQty, "Closed",
                  np.where(pos.Received > 0, "Partially Received", "Open"))
pos = pos.drop(columns="Received")

# ---------- lab tests ----------
TESTS = {"Clothing": ["Colour fastness", "Fabric shrinkage", "Seam strength"],
         "Footwear": ["Sole bond strength", "Flex test", "Abrasion"],
         "Accessories": ["Tensile strength", "Colour fastness", "Zip cycle test"],
         "Home": ["Colour fastness", "Fabric shrinkage", "Material safety"],
         "Kids": ["Colour fastness", "Small parts safety", "Seam strength"]}
DEFECTS = ["Colour bleed", "Seam failure", "Shrinkage over limit", "Weak bond", "Surface crack", "Safety limit exceeded"]
g = grn.merge(pos[["POLineID", "VendorID", "SKU"]], on="POLineID")
g = g.merge(products[["SKU", "Category"]], on="SKU")
g = g[rng.random(len(g)) < 0.17]
lt = []
for r in g.itertuples():
    for t in rng.choice(TESTS[r.Category], size=int(rng.integers(1, 3)), replace=False):
        sample = r.ReceiptDate + pd.Timedelta(days=int(rng.integers(0, 3)))
        turn = int(rng.integers(2, 6)) + (int(rng.integers(0, 4)) if sample.year == 2025 else 0)
        res = sample + pd.Timedelta(days=turn)
        if res > END:
            continue
        fail = rng.random() < LAB_FAIL[r.VendorID]
        lt.append((r.GRNID, str(rng.choice(labs.LabID)), r.SKU, r.VendorID, sample, res, str(t),
                   "Fail" if fail else "Pass", str(rng.choice(DEFECTS)) if fail else ""))
lab_tests = pd.DataFrame(lt, columns=["GRNID", "LabID", "SKU", "VendorID", "SampleDate", "ResultDate", "TestType", "Result", "DefectCode"])
lab_tests.insert(0, "TestID", [f"T{i+1:06d}" for i in range(len(lab_tests))])

# ---------- stores ----------
# 48 stores, 12 per region. Each sales row is given to one store in its DC's region that was open that day,
# weighted by store size and a store "performance" factor. Uses its own random generator, so the other tables
# (and their totals) are exactly the same as before stores were added.
srng = np.random.default_rng(SEED + 100)
CITIES = {"North": [("Gurugram", "Haryana"), ("New Delhi", "Delhi"), ("Noida", "Uttar Pradesh"), ("Chandigarh", "Chandigarh"),
                    ("Jaipur", "Rajasthan"), ("Lucknow", "Uttar Pradesh"), ("Ludhiana", "Punjab"), ("Dehradun", "Uttarakhand")],
          "South": [("Chennai", "Tamil Nadu"), ("Bengaluru", "Karnataka"), ("Hyderabad", "Telangana"), ("Kochi", "Kerala"),
                    ("Coimbatore", "Tamil Nadu"), ("Mysuru", "Karnataka"), ("Visakhapatnam", "Andhra Pradesh"), ("Madurai", "Tamil Nadu")],
          "East": [("Kolkata", "West Bengal"), ("Bhubaneswar", "Odisha"), ("Patna", "Bihar"), ("Guwahati", "Assam"),
                   ("Ranchi", "Jharkhand"), ("Siliguri", "West Bengal"), ("Durgapur", "West Bengal"), ("Cuttack", "Odisha")],
          "West": [("Mumbai", "Maharashtra"), ("Pune", "Maharashtra"), ("Ahmedabad", "Gujarat"), ("Surat", "Gujarat"),
                   ("Nagpur", "Maharashtra"), ("Vadodara", "Gujarat"), ("Indore", "Madhya Pradesh"), ("Nashik", "Maharashtra")]}
MANAGERS = {"North": "Rohit Malhotra", "South": "Lakshmi Narayanan", "East": "Arindam Sen", "West": "Neha Kulkarni"}
FORMATS = [("Flagship", 24000, 36000), ("Standard", 12000, 20000), ("Express", 5000, 9000)]
st = []
for region in ["North", "South", "East", "West"]:
    wh = warehouses.loc[warehouses.Region == region, "WarehouseID"].iloc[0]
    cities = CITIES[region]
    for k in range(12):
        city, state = cities[k % len(cities)] if k < len(cities) else cities[int(srng.integers(0, 4))]
        fmt, lo, hi = FORMATS[0] if k < 2 else (FORMATS[1] if k < 8 else FORMATS[2])
        if k < 8:
            opened = pd.Timestamp("2016-01-01") + pd.Timedelta(days=int(srng.integers(0, 2500)))
        elif k < 10:
            opened = pd.Timestamp("2024-02-01") + pd.Timedelta(days=int(srng.integers(0, 300)))   # new in 2024
        else:
            opened = pd.Timestamp("2023-01-01") + pd.Timedelta(days=int(srng.integers(0, 330)))
        if region == "West" and k == 11:
            opened = pd.Timestamp("2025-03-15")                                                  # new in 2025
        if region == "South" and k == 11:
            opened = pd.Timestamp("2025-06-10")
        st.append((region, wh, city, state, fmt, int(srng.integers(lo, hi) // 100 * 100), opened,
                   float(np.clip(srng.lognormal(0, 0.28), 0.55, 1.8)), MANAGERS[region]))
stores = pd.DataFrame(st, columns=["Region", "WarehouseID", "City", "State", "Format", "SizeSqFt", "OpenDate", "Perf", "RegionManager"])
stores.insert(0, "StoreID", [f"S{i+1:03d}" for i in range(len(stores))])
base = stores.City + np.where(stores.Format == "Express", " Express", "")
dup = stores.assign(b=base).groupby("b").cumcount()
stores.insert(1, "StoreName", "Brightwell " + base + np.where(dup > 0, " " + (dup + 1).astype(str), ""))
stores.loc[stores.StoreID == "S025", "Perf"] = 0.5      # a big store that underperforms (Kolkata flagship)
stores.loc[stores.StoreID == "S013", "Perf"] = 1.7      # a star store (Chennai flagship)
store_col = np.empty(len(sales), dtype=object)
for (wh, d), idx in sales.groupby(["WarehouseID", "Date"]).groups.items():
    cand = stores[(stores.WarehouseID == wh) & (stores.OpenDate <= d)]
    w = (cand.SizeSqFt * cand.Perf).to_numpy(); w = w / w.sum()
    store_col[np.asarray([sales.index.get_loc(i) for i in idx])] = srng.choice(cand.StoreID.to_numpy(), size=len(idx), p=w)
sales.insert(3, "StoreID", store_col)
stores = stores.drop(columns="Perf")

# ---------- scale to a realistic chain size ----------
# The simulation runs at 1/20 of real volume. Multiplying every unit and rupee amount by 20 gives
# ~Rs 7,600 sales per sq ft a year, in line with Indian fashion/value retailers (about Rs 7,000 to 18,000).
# Every ratio (OTIF, margin, stock days, GMROI, YoY) stays exactly the same.
SCALE = 20
sales["UnitsSold"] *= SCALE
sales["NetSales"] = (sales.NetSales * SCALE).round(2)
inventory["OnHandQty"] *= SCALE
pos["OrderedQty"] *= SCALE
grn["ReceivedQty"] *= SCALE
grn["RejectedQty"] *= SCALE

# ---------- write ----------
vendors = vendors.drop(columns="PromisedLeadDays")
products = products[["SKU", "ProductName", "Category", "SubCategory", "Gender", "MRP", "UnitCost", "PrimaryVendorID", "LaunchDate"]]
for name, df in {"vendors": vendors, "products": products, "warehouses": warehouses, "stores": stores, "labs": labs,
                 "purchase_orders": pos, "goods_receipts": grn, "sales": sales,
                 "inventory_snapshot": inventory, "lab_tests": lab_tests}.items():
    df.to_csv(OUT / f"{name}.csv", index=False, date_format="%Y-%m-%d")
    print(f"{name:20s}{len(df):>9,d} rows")
