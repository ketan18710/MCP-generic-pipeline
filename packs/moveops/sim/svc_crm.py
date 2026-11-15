"""CRM tools for the MoveOps simulator (crm_<verb>), fitted to the recorded platform outputs of the 42 MoveOps runs.

Tables: crm.crm_companies, crm.crm_contacts, crm.crm_deals, crm.crm_engagements, crm.crm_leads (varchar columns;
contact_ids / company_ids are JSON array text; createdate is an ISO string with Z).

Measured platform behaviour:
- Records are the stored columns verbatim in a fixed key order per type (below); stored strings pass through as they
  are ("" stays "", the literal text "null" stays "null", NULL is null); id-list columns are parsed into JSON lists.
- search_companies(name), search_contacts(full_name), search_deals(dealname, company_id), search_leads: one
  case-insensitive substring of the name field ("Anand Mehta" finds "Dr. Anand Mehta"; "Patricia" finds both Patricia
  Langford contacts); company_id is an exact match. Results ordered by id in byte (C) order; envelope
  {"<plural>": [...], "next_cursor": null}.
- list_engagements: no filter returns every engagement (16 in the base, id C order, matching a recorded 43 KB call);
  company_ids / contact_ids keep an engagement whose own id list shares an id with the given list; `limit` (passed by
  runs, not in the catalog) caps the list.
- get_<type>(id): the bare record.
- create_engagement: id is a 32-hex uuid, createdate the clock (second precision, Z), missing title / description /
  phone stored and echoed as null, missing id lists as [].
"""
import json, uuid

import db
from registry import ToolError, ctx, tool

COMPANY = ["id", "name", "contact_ids", "domain", "address", "address2", "city", "state", "country", "zip", "phone",
           "industry", "annualrevenue", "numberofemployees", "description", "type", "createdate"]
CONTACT = ["id", "full_name", "email", "company_id", "company", "address", "city", "state", "country", "zip", "phone",
           "mobilephone", "jobtitle", "website", "createdate"]
DEAL = ["id", "dealname", "dealstage", "company_id", "amount", "closedate", "description", "pipeline", "createdate"]
ENGAGEMENT = ["id", "engagement_type", "body", "contact_ids", "company_ids", "title", "description", "phone",
              "createdate"]
LEAD = ["id", "full_name", "email", "company_id", "company", "phone", "mobilephone", "jobtitle", "address", "city",
        "state", "zip", "country", "website", "industry", "annualrevenue", "numberofemployees", "leadsource", "rating",
        "notes", "status", "createdate"]
LISTS = ("contact_ids", "company_ids")


def _like(s):
    return "%" + str(s).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def _ids(v):
    if v is None:
        return []
    if isinstance(v, list):
        return v
    try:
        o = json.loads(v)
    except Exception:
        return [v] if isinstance(v, str) and v else []
    return o if isinstance(o, list) else [o]


def _rec(r, keys):
    return {k: (_ids(r.get(k)) if k in LISTS else r.get(k)) for k in keys}


def _select(table, keys, where=""):
    return [_rec(r, keys) for r in db.rows(f'select * from crm.{table} {where} order by id collate "C"')]


def _get(table, keys, rid, label):
    rs = db.rows(f"select * from crm.{table} where id = {db.lit(str(rid))}")
    if not rs:
        raise ToolError({"error": f"{label} with id {rid} not found"})
    return _rec(rs[0], keys)


def _now():
    return ctx()["now"][:19] + "Z"


def _cap(rs, limit):
    try:
        n = int(limit)
    except (TypeError, ValueError):
        return rs
    return rs[:max(0, n)]


def _where(a, name_key, col):
    c = []
    if a.get(name_key) not in (None, ""):
        c.append(f"{col} ilike {db.lit(_like(a[name_key]))}")
    if a.get("company_id") not in (None, ""):
        c.append(f"company_id = {db.lit(a['company_id'])}")
    return ("where " + " and ".join(c)) if c else ""


@tool("crm_health")
def crm_health(a):
    return {"status": "ok"}


@tool("crm_search_companies")
def crm_search_companies(a):
    w = f"where name ilike {db.lit(_like(a['name']))}" if a.get("name") not in (None, "") else ""
    return {"companies": _select("crm_companies", COMPANY, w), "next_cursor": None}


@tool("crm_search_contacts")
def crm_search_contacts(a):
    w = f"where full_name ilike {db.lit(_like(a['full_name']))}" if a.get("full_name") not in (None, "") else ""
    return {"contacts": _select("crm_contacts", CONTACT, w), "next_cursor": None}


@tool("crm_search_deals")
def crm_search_deals(a):
    return {"deals": _select("crm_deals", DEAL, _where(a, "dealname", "dealname")), "next_cursor": None}


@tool("crm_search_leads")
def crm_search_leads(a):
    return {"leads": _select("crm_leads", LEAD, _where(a, "full_name", "full_name")), "next_cursor": None}


@tool("crm_get_company")
def crm_get_company(a):
    return _get("crm_companies", COMPANY, a.get("id"), "Company")


@tool("crm_get_contact")
def crm_get_contact(a):
    return _get("crm_contacts", CONTACT, a.get("id"), "Contact")


@tool("crm_get_deal")
def crm_get_deal(a):
    return _get("crm_deals", DEAL, a.get("id"), "Deal")


@tool("crm_get_lead")
def crm_get_lead(a):
    return _get("crm_leads", LEAD, a.get("id"), "Lead")


@tool("crm_list_engagements")
def crm_list_engagements(a):
    rs = _select("crm_engagements", ENGAGEMENT)
    for k in ("company_ids", "contact_ids"):
        if a.get(k):
            want = set(_ids(a[k]))
            rs = [r for r in rs if want & set(r[k])]
    return {"engagements": _cap(rs, a.get("limit")), "next_cursor": None}


@tool("crm_create_engagement")
def crm_create_engagement(a):
    if a.get("engagement_type") in (None, "") or a.get("body") is None:
        raise ToolError({"error": "engagement_type and body are required"})
    rec = {"id": uuid.uuid4().hex, "engagement_type": a["engagement_type"], "body": a["body"],
           "contact_ids": _ids(a.get("contact_ids")), "company_ids": _ids(a.get("company_ids")),
           "title": a.get("title"), "description": a.get("description"), "phone": a.get("phone"),
           "createdate": _now()}
    cols = ", ".join(ENGAGEMENT)
    vals = ", ".join(db.lit(json.dumps(rec[k]) if k in LISTS else rec[k]) for k in ENGAGEMENT)
    db.execute(f"insert into crm.crm_engagements ({cols}) values ({vals})")
    return rec


@tool("crm_update_deal_stage")
def crm_update_deal_stage(a):
    _get("crm_deals", DEAL, a.get("id"), "Deal")
    db.execute(f"update crm.crm_deals set dealstage = {db.lit(a.get('dealstage'))} where id = {db.lit(str(a['id']))}")
    return _get("crm_deals", DEAL, a.get("id"), "Deal")


# ------------------------------------------------ never called in the 42 runs: shapes inferred, not measured
# (create = 32-hex uuid id + createdate clock + the record echoed, as crm_create_engagement measures; delete = a status)

def _create(table, keys, a, required, defaults=None):
    for k in required:
        if a.get(k) in (None, ""):
            raise ToolError({"error": f"{k} is required"})
    rec = {k: None for k in keys}
    rec.update(defaults or {})
    rec.update({k: a[k] for k in keys if k in a and k not in ("id", "createdate")})
    rec["id"], rec["createdate"] = uuid.uuid4().hex, _now()
    for k in LISTS:
        if k in rec:
            rec[k] = _ids(rec[k])
    vals = ", ".join(db.lit(json.dumps(rec[k]) if k in LISTS else rec[k]) for k in keys)
    db.execute(f"insert into crm.{table} ({', '.join(keys)}) values ({vals})")
    return rec


@tool("crm_create_company")
def crm_create_company(a):
    return _create("crm_companies", COMPANY, a, ["name"], {"contact_ids": []})


@tool("crm_create_contact")
def crm_create_contact(a):
    return _create("crm_contacts", CONTACT, a, ["full_name", "email"])


@tool("crm_create_deal")
def crm_create_deal(a):
    return _create("crm_deals", DEAL, a, ["dealname", "dealstage"])


@tool("crm_create_lead")
def crm_create_lead(a):
    return _create("crm_leads", LEAD, a, ["full_name", "email"])


def _delete(table, rid, label):
    if not db.rows(f"select id from crm.{table} where id = {db.lit(str(rid))}"):
        raise ToolError({"error": f"{label} with id {rid} not found"})
    db.execute(f"delete from crm.{table} where id = {db.lit(str(rid))}")
    return {"status": "deleted", "id": rid}


@tool("crm_delete_company")
def crm_delete_company(a):
    return _delete("crm_companies", a.get("id"), "Company")


@tool("crm_delete_contact")
def crm_delete_contact(a):
    return _delete("crm_contacts", a.get("id"), "Contact")


@tool("crm_delete_deal")
def crm_delete_deal(a):
    return _delete("crm_deals", a.get("id"), "Deal")


@tool("crm_delete_lead")
def crm_delete_lead(a):
    return _delete("crm_leads", a.get("id"), "Lead")


@tool("crm_delete_engagement")
def crm_delete_engagement(a):
    return _delete("crm_engagements", a.get("id"), "Engagement")


@tool("crm_update_lead_status")
def crm_update_lead_status(a):
    _get("crm_leads", LEAD, a.get("id"), "Lead")
    db.execute(f"update crm.crm_leads set status = {db.lit(a.get('status'))} where id = {db.lit(str(a['id']))}")
    return _get("crm_leads", LEAD, a.get("id"), "Lead")
