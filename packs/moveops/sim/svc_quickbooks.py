"""QuickBooks tools for the MoveOps simulator, fitted to recorded platform outputs (golden_*.json and the other saved
MoveOps trajectories).

Rewritten from the StarPM copy: MoveOps names the tools quickbooks_<verb> and keeps one table per entity
(quickbooks.{accounts,bills,customers,invoices,items,vendors}) with QuickBooks-cased columns; object columns (BillAddr,
CustomerRef, Line...) are JSON text. StarPM had one quickbooks_entities table and a QueryResponse envelope.

Measured platform behaviour:
- Envelope: {"message": "<Entities> retrieved", "<entities>": [...], "total": <count returned>, "next_cursor": null}.
- An entity renders in a fixed key order per type (below); NULL and "" columns are left out, JSON columns are parsed, money
  columns (Balance, TotalAmt) are floats; a plain text column holding "null" stays the string "null".
- Rows come in the table's physical (heap) order (an UPDATEd row moves to the end), not by Id.
- search_customers/vendors/bills take criteria [{field, operator, value}]: "=" compares the stored column text, so a
  bare id against an object column (VendorRef = "vendor_swift") matches nothing; LIKE is a case-insensitive substring
  with "%" as wildcards (a value with no "%" is a substring); a criterion on a field the entity lacks is ignored.
  Other parameters (search_vendors "name") are ignored.
- search_invoices takes criteria as a dict {field: value} of the same "=" comparisons (so CustomerRef = "cust_x"
  matches nothing); a "limit" key limits.
- show_data (every recorded call was cut for size): all six entity lists under their table names, offset/limit per
  list. The recorded sizes (135,580 / 136,600 chars) are 85 chars above this shape's, so its envelope differs a little.
- get_bill: {"message": "Bill retrieved successfully", "bill": {...}}; an unknown id gives the result
  {"error": "Bill not found: <id>", "code": "not_found"} (a normal result, not the error form).
"""
import json, re

import db
from registry import ToolError, tool

ORDER = {
    "customers": ["Id", "SyncToken", "DisplayName", "Active", "Taxable", "Balance", "GivenName", "MiddleName",
                  "FamilyName", "CompanyName", "PrintOnCheckName", "PrimaryPhone", "PrimaryEmailAddr", "BillAddr",
                  "ShipAddr", "Notes", "SalesTermRef", "MetaData"],
    "vendors": ["Id", "SyncToken", "DisplayName", "Active", "Vendor1099", "Balance", "GivenName", "FamilyName",
                "CompanyName", "PrimaryPhone", "PrimaryEmailAddr", "BillAddr", "MetaData"],
    "invoices": ["Id", "SyncToken", "CustomerRef", "TotalAmt", "Balance", "Line", "DocNumber", "TxnDate", "DueDate",
                 "BillEmail", "BillAddr", "ShipAddr", "MetaData"],
    "bills": ["Id", "SyncToken", "VendorRef", "TotalAmt", "Balance", "DueDate", "Line", "DocNumber", "TxnDate",
              "MetaData"],
    "accounts": ["Id", "SyncToken", "Name", "AccountType", "AccountSubType", "Classification", "Description",
                 "Active", "SubAccount", "FullyQualifiedName", "CurrentBalance", "CurrentBalanceWithSubAccounts",
                 "MetaData"],
    "items": ["Id", "SyncToken", "Name", "Type", "Description", "Active", "Taxable", "UnitPrice", "IncomeAccountRef",
              "ExpenseAccountRef", "FullyQualifiedName", "MetaData"],
}
JSON_COLS = {"BillAddr", "ShipAddr", "PrimaryPhone", "PrimaryEmailAddr", "SalesTermRef", "CustomerRef", "VendorRef",
             "Line", "BillEmail", "MetaData", "IncomeAccountRef", "ExpenseAccountRef"}
FLOAT_COLS = {"Balance", "TotalAmt", "CurrentBalance", "CurrentBalanceWithSubAccounts", "UnitPrice"}
LABEL = {"customers": "Customers", "vendors": "Vendors", "invoices": "Invoices", "bills": "Bills",
         "accounts": "Accounts", "items": "Items"}


def _cols(table):
    return [r["column_name"] for r in db.rows(
        f"select column_name from information_schema.columns where table_schema = 'quickbooks' "
        f"and table_name = {db.lit(table)} order by ordinal_position")]


def _render(table, r):
    out = {}
    keys = ORDER[table] + [k for k in r if k not in ORDER[table] and k != "_ctid"]
    for k in keys:
        if k not in r or r[k] is None or r[k] == "":
            continue
        v = r[k]
        if k in JSON_COLS and isinstance(v, str):
            try:
                v = json.loads(v)
            except Exception:
                pass
        elif k in FLOAT_COLS and isinstance(v, (int, float)) and not isinstance(v, bool):
            v = float(v)
        out[k] = v
    return out


def _all(table):
    return db.rows(f"select * from quickbooks.{table} order by ctid")


def _text(v):
    if v is None:
        return None
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _like(pattern, s):
    p = str(pattern)
    if "%" not in p and "_" not in p:
        return p.lower() in s.lower()
    rx = "".join(".*" if c == "%" else "." if c == "_" else re.escape(c) for c in p)
    return re.fullmatch(rx, s, re.S | re.I) is not None


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _match(row, field, op, value):
    if field not in row:
        return True  # a criterion on a field the entity lacks is ignored
    raw = row[field]
    if raw is None:
        return False
    s = _text(raw)
    op = (op or "=").upper()
    if op == "LIKE":
        return _like(value, s)
    if op in ("=", "=="):
        if isinstance(raw, (int, float)) and not isinstance(raw, bool) and _num(value) is not None:
            return float(raw) == _num(value)
        return s == _text(value)
    if op in ("!=", "<>"):
        return s != _text(value)
    if op == "IN":
        vals = value if isinstance(value, list) else [value]
        return s in {_text(v) for v in vals}
    if op in ("<", ">", "<=", ">="):
        a, b = _num(raw), _num(value)
        if a is None or b is None:
            a, b = s, _text(value)
        return {"<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}[op]
    return True


def _criteria_list(c):
    if isinstance(c, dict):
        c = [c] if "field" in c else [{"field": k, "operator": "=", "value": v} for k, v in c.items()]
    out = []
    for x in c or []:
        if isinstance(x, dict) and x.get("field"):
            out.append((x.get("field"), x.get("operator"), x.get("value")))
    return out


def _search(table, a, crit):
    rs = [r for r in _all(table) if all(_match(r, f, o, v) for f, o, v in crit)]
    if a.get("desc") or a.get("asc"):
        key = a.get("desc") or a.get("asc")
        rs.sort(key=lambda r: (r.get(key) is None, r.get(key) if r.get(key) is not None else ""),
                reverse=bool(a.get("desc")))
    off = a.get("offset") if isinstance(a.get("offset"), int) else 0
    lim = a.get("limit")
    if not a.get("fetchAll") and isinstance(lim, int) and lim > 0:
        rs = rs[off:off + lim]
    elif off:
        rs = rs[off:]
    items = [_render(table, r) for r in rs]
    if a.get("count"):
        return {"message": f"{LABEL[table]} retrieved", "count": len(items)}
    return {"message": f"{LABEL[table]} retrieved", table: items, "total": len(items), "next_cursor": None}


@tool("quickbooks_health")
def quickbooks_health(a):
    return {"status": "healthy", "service": "quickbooks"}


@tool("quickbooks_search_customers")
def search_customers(a):
    return _search("customers", a, _criteria_list(a.get("criteria")))


@tool("quickbooks_search_vendors")
def search_vendors(a):
    return _search("vendors", a, _criteria_list(a.get("criteria")))


@tool("quickbooks_search_bills")
def search_bills(a):
    return _search("bills", a, _criteria_list(a.get("criteria")))


@tool("quickbooks_search_accounts")
def search_accounts(a):
    return _search("accounts", a, _criteria_list(a.get("criteria")))


@tool("quickbooks_search_invoices")
def search_invoices(a):
    c = a.get("criteria")
    b = dict(a)
    if isinstance(c, dict):
        c = dict(c)
        for k in ("limit", "offset", "asc", "desc", "fetchAll", "count"):
            if k in c:
                b[k] = c.pop(k)
    return _search("invoices", b, _criteria_list(c))


def _get(table, single, eid):
    r = db.rows(f"select * from quickbooks.{table} where \"Id\" = {db.lit(str(eid))}")
    if not r:
        return {"error": f"{single.capitalize()} not found: {eid}", "code": "not_found"}
    return {"message": f"{single.capitalize()} retrieved successfully", single: _render(table, r[0])}


@tool("quickbooks_get_bill")
def get_bill(a):
    return _get("bills", "bill", a.get("id"))


@tool("quickbooks_get_customer")
def get_customer(a):
    return _get("customers", "customer", a.get("id"))


@tool("quickbooks_get_vendor")
def get_vendor(a):
    return _get("vendors", "vendor", a.get("id"))


@tool("quickbooks_read_invoice")
def read_invoice(a):
    return _get("invoices", "invoice", a.get("invoice_id") or a.get("id"))


@tool("quickbooks_show_data")
def show_data(a):
    off = a.get("offset") if isinstance(a.get("offset"), int) else 0
    lim = a.get("limit") if isinstance(a.get("limit"), int) else None
    out = {}
    for t in ("customers", "vendors", "accounts", "items", "invoices", "bills"):
        rs = [_render(t, r) for r in _all(t)]
        out[t] = rs[off:off + lim] if lim else rs[off:]
    return out
