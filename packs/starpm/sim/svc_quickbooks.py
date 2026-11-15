"""QuickBooks tools for the StarPM simulator, fitted to recorded platform outputs (golden_*.json).

The universe keeps every QuickBooks entity in one table, quickbooks.quickbooks_entities, keyed (id, entity_type)
(the platform's _changelog row_id). The entity's QBO body is `properties`; the columns hold sync_token, active and
the created/updated times.

Measured platform behaviour:
- Envelope: {"QueryResponse": {"<Entity>": [...], "startPosition", "maxResults", "totalCount"}, "time": clock with
  microseconds}. get_* returns {"QueryResponse": {"<Entity>": [one]}, "time"}.
- An entity renders as its properties, then Id, SyncToken, MetaData (from the columns, only when properties has none),
  Active (from the column, only when properties has none), domain "QBO", sparse false.
- search_*: `query` is a case-insensitive substring of the properties JSON text (so a vendor name, a memo word, an
  amount such as "8400" from 8400.0, or an SQL string, which then matches nothing). `filters` {key: value} compares
  properties->>key as text (so {"VendorRef": "200"} matches nothing: VendorRef is an object). `active` filters the
  Active flag. Ordered by Id (bytewise); start_position 1-based; max_results default 100; maxResults is the count
  returned, totalCount the count matched.
- update-*: a merge of the given properties (sparse dropped) onto the stored ones, SyncToken + 1, MetaData unchanged;
  returns the entity in a get envelope. delete-*: {"<Entity>": {"Id", "status": "Deleted", "domain": "QBO"}, "time"}.
- Reports (get_balance_sheet etc.) are all-zero shells over the accounts; their EndPeriod on the platform was the
  wall-clock date of the run, so they cannot match exactly.
"""
import json, os, random

import db
from registry import ToolError, ctx, tool

# tool stem -> (entity_type in the table, QBO entity name)
ENTITIES = {
    "account": ("account", "Account"), "attachable": ("attachable", "Attachable"),
    "bill_payment": ("bill_payment", "BillPayment"), "bill": ("bill", "Bill"), "budget": ("budget", "Budget"),
    "class": ("class", "Class"), "credit_memo": ("credit_memo", "CreditMemo"), "customer": ("customer", "Customer"),
    "department": ("department", "Department"), "deposit": ("deposit", "Deposit"), "employee": ("employee", "Employee"),
    "estimate": ("estimate", "Estimate"), "invoice": ("invoice", "Invoice"), "item": ("item", "Item"),
    "journal_entry": ("journal_entry", "JournalEntry"), "payment_method": ("payment_method", "PaymentMethod"),
    "payment": ("payment", "Payment"), "purchase_order": ("purchase_order", "PurchaseOrder"),
    "purchase": ("purchase", "Purchase"), "refund_receipt": ("refund_receipt", "RefundReceipt"),
    "sales_receipt": ("sales_receipt", "SalesReceipt"), "tax_agency": ("tax_agency", "TaxAgency"),
    "tax_code": ("tax_code", "TaxCode"), "tax_rate": ("tax_rate", "TaxRate"), "term": ("term", "Term"),
    "time_activity": ("time_activity", "TimeActivity"), "transfer": ("transfer", "Transfer"),
    "vendor_credit": ("vendor_credit", "VendorCredit"), "vendor": ("vendor", "Vendor"),
}
PLURAL = {"account": "accounts", "attachable": "attachables", "bill_payment": "bill_payments", "bill": "bills",
          "budget": "budgets", "class": "classes", "credit_memo": "credit_memos", "customer": "customers",
          "department": "departments", "deposit": "deposits", "employee": "employees", "estimate": "estimates",
          "invoice": "invoices", "item": "items", "journal_entry": "journal_entries",
          "payment_method": "payment_methods", "payment": "payments", "purchase_order": "purchase_orders",
          "purchase": "purchases", "refund_receipt": "refund_receipts", "sales_receipt": "sales_receipts",
          "tax_agency": "tax_agencies", "tax_code": "tax_codes", "tax_rate": "tax_rates", "term": "terms",
          "time_activity": "time_activities", "transfer": "transfers", "vendor_credit": "vendor_credits",
          "vendor": "vendors"}
HYPHEN = {"bill", "vendor"}  # get-bill, update-bill, create-bill, delete-bill, get-vendor, ...


def _clock():
    if os.environ.get("HG_NOW"):
        return ctx()["now"]
    return "2026-07-01T14:00:00Z"


def _now_us():
    s = _clock().replace("Z", "")
    if "." not in s:
        s += ".000000"
    return s[:26] + "Z"


def _fault(msg, code="610", detail=None):
    raise ToolError({"Fault": {"Error": [{"Message": msg, "Detail": detail or msg, "code": code}],
                               "type": "ValidationFault"}, "time": _now_us()})


def _render(r):
    p = dict(r.get("properties") or {})
    p.pop("Id", None)
    p.pop("SyncToken", None)
    out = dict(p)
    out["Id"] = r["id"]
    out["SyncToken"] = r.get("sync_token") or "0"
    if "MetaData" not in p:
        out["MetaData"] = {"CreateTime": r.get("created_time"), "LastUpdatedTime": r.get("last_updated_time")}
    if "Active" not in p:
        out["Active"] = r.get("active") if r.get("active") is not None else True
    out["domain"] = "QBO"
    out["sparse"] = False
    return out


COLS = "entity_type, id, sync_token, properties, active, created_time, last_updated_time"


def _one(etype, eid):
    r = db.rows(f"select {COLS} from quickbooks.quickbooks_entities where entity_type = {db.lit(etype)} "
                f"and id = {db.lit(str(eid))}")
    return r[0] if r else None


def _int(v, d):
    try:
        return int(v) if v is not None and v != "" else d
    except (TypeError, ValueError):
        return d


def _search(stem, a):
    etype, name = ENTITIES[stem]
    w = [f"entity_type = {db.lit(etype)}"]
    q = a.get("query")
    if q not in (None, ""):
        w.append(f"properties::text ilike {db.lit('%' + str(q).replace(chr(92), chr(92) * 2).replace('%', chr(92) + '%').replace('_', chr(92) + '_') + '%')}")
    flt = a.get("filters")
    if isinstance(flt, dict):
        for k, v in flt.items():
            if isinstance(v, (dict, list)):
                w.append(f"properties->{db.lit(k)} = {db.lit(json.dumps(v))}::jsonb")
            elif isinstance(v, bool):
                w.append(f"properties->>{db.lit(k)} = {db.lit('true' if v else 'false')}")
            elif v is None:
                w.append(f"properties->{db.lit(k)} is null")
            else:
                w.append(f"properties->>{db.lit(k)} = {db.lit(str(v))}")
    act = a.get("active")
    if isinstance(act, bool):
        w.append(f"coalesce((properties->>'Active')::boolean, active, true) = {db.lit(act)}")
    rs = db.rows(f"select {COLS} from quickbooks.quickbooks_entities where {' and '.join(w)} "
                 f"order by id collate \"C\"")
    start = max(1, _int(a.get("start_position"), 1))
    mx = _int(a.get("max_results"), 100)
    if mx is None or mx <= 0:
        mx = 100
    page = rs[start - 1:start - 1 + mx]
    return {"QueryResponse": {name: [_render(r) for r in page], "startPosition": start, "maxResults": len(page),
                              "totalCount": len(rs)}, "time": _now_us()}


def _get(stem, eid):
    etype, name = ENTITIES[stem]
    if eid in (None, ""):
        _fault("Id is required", "2020", "Required param missing, need to supply the required value for the API")
    r = _one(etype, eid)
    if not r:
        _fault("Object Not Found", "610", f"Object Not Found : Something you're trying to use has been made "
                                          f"inactive or is not found. {name} with Id {eid} not found")
    return {"QueryResponse": {name: [_render(r)]}, "time": _now_us()}


def _update(stem, a):
    etype, name = ENTITIES[stem]
    props = dict(a.get("properties") or {})
    eid = a.get("id") or props.get("Id")
    if eid in (None, ""):
        _fault("Id is required", "2020", "Required param missing, need to supply the required value for the API")
    r = _one(etype, eid)
    if not r:
        _fault("Object Not Found", "610", f"Object Not Found : {name} with Id {eid} not found")
    for k in ("sparse", "Id", "SyncToken", "domain"):
        props.pop(k, None)
    cur = dict(r.get("properties") or {})
    cur.update(props)
    tok = str(_int(r.get("sync_token"), 0) + 1)
    act = props.get("Active", r.get("active"))
    db.execute(f"update quickbooks.quickbooks_entities set properties = {db.lit(json.dumps(cur))}::jsonb, "
               f"sync_token = {db.lit(tok)}, active = {db.lit(act if isinstance(act, bool) else r.get('active'))}, "
               f"last_updated_time = {db.lit(_now_us())} where entity_type = {db.lit(etype)} and id = {db.lit(str(eid))}")
    return {"QueryResponse": {name: [_render(_one(etype, eid))]}, "time": _now_us()}


def _new_id():
    return str(random.randint(100000000000, 999999999999))


def _create(stem, a):
    etype, name = ENTITIES[stem]
    props = dict(a.get("properties") or {})
    for k in ("sparse", "Id", "SyncToken", "domain"):
        props.pop(k, None)
    eid = _new_id()
    while _one(etype, eid):
        eid = _new_id()
    now = _now_us()
    if etype not in ("vendor", "customer", "account", "item", "term", "employee", "class", "department") \
            and "MetaData" not in props:
        props["MetaData"] = {"CreateTime": now[:19] + "Z", "LastUpdatedTime": now[:19] + "Z"}
    if isinstance(props.get("Line"), list):
        for i, ln in enumerate(props["Line"]):
            if isinstance(ln, dict) and "Id" not in ln:
                ln["Id"] = str(i + 1)
    if etype in ("bill", "invoice") and "TotalAmt" not in props:
        tot = sum(float(l.get("Amount") or 0) for l in props.get("Line") or [] if isinstance(l, dict))
        props["TotalAmt"] = tot
        props.setdefault("Balance", tot)
    act = props.get("Active", True)
    db.execute(f"insert into quickbooks.quickbooks_entities ({COLS}) values ({db.lit(etype)}, {db.lit(eid)}, '0', "
               f"{db.lit(json.dumps(props))}::jsonb, {db.lit(bool(act))}, {db.lit(now)}, {db.lit(now)})")
    return {"QueryResponse": {name: [_render(_one(etype, eid))]}, "time": now}


def _delete(stem, a):
    etype, name = ENTITIES[stem]
    eid = a.get("id")
    if not _one(etype, eid):
        _fault("Object Not Found", "610", f"Object Not Found : {name} with Id {eid} not found")
    db.execute(f"delete from quickbooks.quickbooks_entities where entity_type = {db.lit(etype)} and id = {db.lit(str(eid))}")
    return {name: {"Id": str(eid), "status": "Deleted", "domain": "QBO"}, "time": _now_us()}


def _sep(stem):
    return "-" if stem in HYPHEN else "_"


def _catalog():
    try:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tool_catalog_flat.json")
        return {t["name"] for t in json.load(open(p)) if t.get("server") == "quickbooks"}
    except Exception:
        return None


def _register():
    """One search/get/update/create/delete tool per entity, for the names the platform's catalog lists."""
    names = _catalog()
    for stem in ENTITIES:
        sep = _sep(stem)
        for nm, fn in ((f"search_{PLURAL[stem]}", lambda a, s=stem: _search(s, a)),
                       (f"get{sep}{stem}", lambda a, s=stem: _get(s, a.get("id"))),
                       (f"update{sep}{stem}", lambda a, s=stem: _update(s, a)),
                       (f"create{sep}{stem}", lambda a, s=stem: _create(s, a)),
                       (f"delete{sep}{stem}", lambda a, s=stem: _delete(s, a))):
            if names is None or nm in names:
                tool(nm)(fn)


_register()


@tool("read_invoice")
def read_invoice(a):
    return _get("invoice", a.get("invoice_id") or a.get("id"))


@tool("read_item")
def read_item(a):
    return _get("item", a.get("item_id") or a.get("id"))


@tool("quickbooks_health")
def quickbooks_health(a):
    return "quickbooks is running and healthy.\nDatabase: postgresql - Connected: True"


@tool("get_company_info")
def get_company_info(a):
    r = db.rows("select * from quickbooks.quickbooks_company_info order by id limit 1")
    if not r:
        _fault("Object Not Found")
    c = r[0]
    out = dict(c.get("properties") or {})
    out["Id"] = str(c.get("id"))
    out["SyncToken"] = c.get("sync_token") or "0"
    out["domain"] = "QBO"
    out["sparse"] = False
    return {"QueryResponse": {"CompanyInfo": [out]}, "time": _now_us()}


@tool("update_company_info")
def update_company_info(a):
    r = db.rows("select * from quickbooks.quickbooks_company_info order by id limit 1")
    if not r:
        _fault("Object Not Found")
    props = dict(r[0].get("properties") or {})
    props.update({k: v for k, v in (a.get("properties") or {}).items() if k not in ("sparse", "Id", "SyncToken")})
    tok = str(_int(r[0].get("sync_token"), 0) + 1)
    db.execute(f"update quickbooks.quickbooks_company_info set properties = {db.lit(json.dumps(props))}::jsonb, "
               f"sync_token = {db.lit(tok)} where id = {db.lit(r[0]['id'])}")
    return get_company_info({})


# ---- reports: all-zero shells (the platform's EndPeriod is the run's wall-clock date)

def _header(name, a):
    end = a.get("end_date") or _clock()[:10]
    start = a.get("start_date") or end[:4] + "-01-01"
    return {"Time": _now_us(), "ReportName": name, "DateMacro": a.get("date_macro") or "This Fiscal Year-to-date",
            "StartPeriod": start, "EndPeriod": end, "Currency": "USD",
            "ReportBasis": a.get("accounting_method") or "Accrual"}


def _accounts():
    return db.rows(f"select {COLS} from quickbooks.quickbooks_entities where entity_type = 'account' "
                   f"order by id collate \"C\"")


def _acct_rows(cols=2):
    rows = []
    for r in _accounts():
        p = r.get("properties") or {}
        cd = [{"value": p.get("Name") or p.get("FullyQualifiedName") or r["id"], "id": r["id"]}, {"value": "0.00"}]
        if cols == 3:
            cd.append({"value": ""})
        rows.append({"type": "Data", "ColData": cd})
    return rows


@tool("get_balance_sheet")
def get_balance_sheet(a):
    return {"Header": _header("BalanceSheet", a), "Columns": {"Column": [{"ColTitle": "Name"}, {"ColTitle": "Amount"}]},
            "Rows": {"Row": _acct_rows()}}


@tool("get_profit_and_loss")
def get_profit_and_loss(a):
    return {"Header": _header("ProfitAndLoss", a), "Columns": {"Column": [{"ColTitle": "Name"}, {"ColTitle": "Amount"}]},
            "Rows": {"Row": _acct_rows()}}


@tool("get_cash_flow")
def get_cash_flow(a):
    return {"Header": _header("CashFlow", a), "Columns": {"Column": [{"ColTitle": "Name"}, {"ColTitle": "Amount"}]},
            "Rows": {"Row": _acct_rows()}}


@tool("get_trial_balance")
def get_trial_balance(a):
    return {"Header": _header("TrialBalance", a),
            "Columns": {"Column": [{"ColTitle": "Account"}, {"ColTitle": "Debit"}, {"ColTitle": "Credit"}]},
            "Rows": {"Row": _acct_rows(3)}}


@tool("get_general_ledger")
def get_general_ledger(a):
    return {"Header": _header("GeneralLedger", a),
            "Columns": {"Column": [{"ColTitle": "Date"}, {"ColTitle": "Transaction Type"}, {"ColTitle": "Num"},
                                   {"ColTitle": "Amount"}]}, "Rows": {"Row": []}}


def _party_report(name, etype, a, key):
    who = a.get(key)
    rs = db.rows(f"select {COLS} from quickbooks.quickbooks_entities where entity_type = {db.lit(etype)} "
                 f"order by id collate \"C\"")
    rows = []
    for r in rs:
        p = r.get("properties") or {}
        nm = p.get("DisplayName") or p.get("CompanyName") or r["id"]
        if who and str(who).lower() not in (nm.lower(), r["id"].lower()):
            continue
        rows.append({"type": "Data", "ColData": [{"value": nm, "id": r["id"]}, {"value": "0.00"}]})
    return {"Header": _header(name, a), "Columns": {"Column": [{"ColTitle": "Name"}, {"ColTitle": "Amount"}]},
            "Rows": {"Row": rows}}


@tool("get_customer_balance")
def get_customer_balance(a):
    return _party_report("CustomerBalance", "customer", a, "customer")


@tool("get_customer_sales")
def get_customer_sales(a):
    return _party_report("CustomerSales", "customer", a, "customer")


@tool("get_aged_receivables")
def get_aged_receivables(a):
    return _party_report("AgedReceivables", "customer", a, "customer")


@tool("get_vendor_balance")
def get_vendor_balance(a):
    return _party_report("VendorBalance", "vendor", a, "vendor")


@tool("get_vendor_expenses")
def get_vendor_expenses(a):
    return _party_report("VendorExpenses", "vendor", a, "vendor")


@tool("get_aged_payables")
def get_aged_payables(a):
    return _party_report("AgedPayables", "vendor", a, "vendor")
