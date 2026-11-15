"""Google Calendar tools (StarPM, Scale agent-env mock) over gcalendar.gcalendar_calendars / gcalendar_events.

As measured on the golden corpora:
- Scope: the persona's own calendar (calendar id = the persona's email); "primary" or no calendarId is that calendar.
  list_calendars lists only it.
- list_events: items are the stored `properties` plus created (created_at), updated (updated_at) and htmlLink
  (https://calendar.google.com/calendar/event?eid=<id>); start time ascending; time window keeps events that overlap
  [startTime, endTime); rows whose properties carry no calendar_id (some seeds) are not listed, as on the platform;
  a time without an offset is read in America/Chicago; fullText is one case-insensitive substring
  over title/summary, description, location and attendee emails (no OR, no term split); default page 250;
  nextPageToken is base64(str(next offset)) without padding. Envelope: kind, summary (calendar id), timeZone,
  accessRole, items[, nextPageToken].
- get_event / update_event look the event up by its row id in the persona's calendar; another id is 404
  "Event '<id>' not found" (the platform's error JSON).
- create_event returns the platform's create shape (kind, id 26 base36 chars, iCalUID, summary, status, creator,
  organizer, start/end as given with the timeZone, htmlLink, description, location, attendees, reminders, created,
  updated) and stores the event so later list_events see it in the stored-properties shape.
"""
import base64
import datetime as dt
import json
import os
import random
import string
import time

import db
from db import lit
from registry import ToolError, ctx, tool

TZ = "America/Chicago"
DEFAULT_PAGE = 250
LINK = "https://calendar.google.com/calendar/event?eid="


def _err(code, message, reason="notFound"):
    return ToolError({"error": {"code": code, "message": message,
                                "errors": [{"reason": reason, "domain": "global", "message": message}]}})


def _persona():
    try:
        return ctx()["persona"]
    except KeyError:
        return os.environ.get("HG_PERSONA", "")


def _stamp():
    """created/updated: the universe clock, fixed (every recorded create_event/update_event shows it unchanged)."""
    return os.environ.get("HG_NOW", "2026-07-01T14:00:00Z")[:19] + ".000000Z"


def _zone(name=None):
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(name or TZ)
    except Exception:
        return dt.timezone(dt.timedelta(hours=-5))


def _parse_time(s, tzname=None):
    """An RFC 3339 time; a naive one is read in the given zone (default America/Chicago); a date is its midnight."""
    if not s:
        return None
    s = str(s).strip()
    try:
        if len(s) == 10:
            d = dt.datetime.fromisoformat(s)
        else:
            d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=_zone(tzname))
    return d


def _cal_id(args):
    c = args.get("calendarId")
    me = _persona()
    if not c or str(c).lower() == "primary":
        return me
    return str(c)


def _calendar(cid):
    r = db.rows(f"select * from gcalendar.gcalendar_calendars where id = {lit(cid)}")
    return r[0] if r else None


def _token(off):
    return base64.b64encode(str(off).encode()).decode().rstrip("=")


def _offset(tok):
    if not tok:
        return 0
    try:
        return int(base64.b64decode(tok + "=" * (-len(tok) % 4)).decode())
    except Exception:
        return 0


def _item(r):
    p = r.get("properties") or {}
    if isinstance(p, str):
        p = json.loads(p)
    o = dict(p)
    o["created"] = r.get("created_at")
    o["updated"] = r.get("updated_at")
    o["htmlLink"] = LINK + r["id"]
    return o


def _text(p):
    parts = [p.get("title"), p.get("summary"), p.get("description"), p.get("location")]
    for a in p.get("attendees") or []:
        if isinstance(a, dict):
            parts.append(a.get("email"))
            parts.append(a.get("displayName"))
    return "\n".join(str(x) for x in parts if x).lower()


@tool("list_calendars")
def list_calendars(args):
    me = _persona()
    rows = db.rows(f"select * from gcalendar.gcalendar_calendars where id = {lit(me)} or owner_email = {lit(me)} order by id")
    items = [{"kind": "calendar#calendarListEntry", "id": r["id"], "summary": r.get("summary") or r["id"],
              "description": r.get("description") or "", "timeZone": r.get("time_zone") or TZ,
              "colorId": r.get("color_id"), "backgroundColor": r.get("background_color"),
              "foregroundColor": r.get("foreground_color"), "accessRole": r.get("access_role") or "owner",
              "primary": bool(r.get("primary")), "selected": bool(r.get("selected"))} for r in rows]
    size = args.get("pageSize")
    off = _offset(args.get("pageToken"))
    res = {"kind": "calendar#calendarList", "items": items}
    if size:
        size = int(size)
        res["items"] = items[off:off + size]
        if off + size < len(items):
            res["nextPageToken"] = _token(off + size)
    return res


@tool("list_events")
def list_events(args):
    cid = _cal_id(args)
    cal = _calendar(cid)
    if cal is None or (cid != _persona() and cal.get("owner_email") != _persona()):
        raise _err(404, f"Calendar '{cid}' not found")
    tzname = args.get("timeZone") or None
    lo = _parse_time(args.get("startTime"), tzname)
    hi = _parse_time(args.get("endTime"), tzname)
    q = (args.get("fullText") or "").strip().lower()
    rows = db.rows("select id, properties, start_dt, end_dt, status, created_at, updated_at, ctid::text as ctid "
                   f"from gcalendar.gcalendar_events where calendar_id = {lit(cid)} and properties->>'calendar_id' = {lit(cid)}")
    hits = []
    for r in rows:
        if (r.get("status") or "confirmed") == "cancelled":
            continue
        s = _parse_time(r.get("start_dt"))
        e = _parse_time(r.get("end_dt")) or s
        if lo and e is not None and e <= lo:
            continue
        if hi and s is not None and s >= hi:
            continue
        p = r.get("properties") or {}
        if q and q not in _text(p):
            continue
        hits.append((s or dt.datetime.min.replace(tzinfo=dt.timezone.utc), r))
    order = (args.get("orderBy") or "startTime").lower()
    if order == "updated":
        hits.sort(key=lambda h: (h[1].get("updated_at") or "", h[1]["id"]))
    else:
        hits.sort(key=lambda h: (h[0], h[1]["id"]))
    size = args.get("pageSize") or DEFAULT_PAGE
    try:
        size = max(1, int(size))
    except Exception:
        size = DEFAULT_PAGE
    off = _offset(args.get("pageToken"))
    page = hits[off:off + size]
    res = {"kind": "calendar#events", "summary": cal.get("summary") or cid, "timeZone": cal.get("time_zone") or TZ,
           "accessRole": cal.get("access_role") or "owner", "items": [_item(r) for _, r in page]}
    if off + size < len(hits):
        res["nextPageToken"] = _token(off + size)
    return res


def _event_row(eid, cid):
    r = db.rows(f"select * from gcalendar.gcalendar_events where id = {lit(eid)} and calendar_id = {lit(cid)}")
    return r[0] if r else None


@tool("get_event")
def get_event(args):
    eid = str(args.get("eventId") or "").strip()
    cid = _cal_id(args)
    r = _event_row(eid, cid)
    if not r:
        raise _err(404, f"Event '{eid}' not found")
    return _item(r)


def _new_event_id():
    alphabet = string.ascii_lowercase + string.digits
    rnd = random.Random(f"{time.time_ns()}{os.getpid()}")
    for _ in range(20):
        i = "".join(rnd.choice(alphabet) for _ in range(26))
        if not db.rows(f"select 1 from gcalendar.gcalendar_events where id = {lit(i)}"):
            return i
    return i


def _norm_time(s, tzname, all_day=False):
    """The stored start/end: {"dateTime": <as given>, "timeZone": tz} (a date for all-day events)."""
    s = str(s or "").strip()
    if all_day or (len(s) == 10 and s[4] == "-"):
        return {"date": s[:10]}
    return {"dateTime": s, "timeZone": tzname or TZ}


def _to_offset_iso(s, tzname):
    d = _parse_time(s, tzname)
    return d.isoformat() if d else s


@tool("create_event")
def create_event(args):
    me = _persona()
    cid = _cal_id(args)
    if _calendar(cid) is None:
        raise _err(404, f"Calendar '{cid}' not found")
    summary = args.get("summary")
    if not summary:
        raise _err(400, "summary is required", "required")
    tzname = args.get("timeZone") or TZ
    all_day = bool(args.get("allDay"))
    start = _norm_time(args.get("startTime"), tzname, all_day)
    end = _norm_time(args.get("endTime"), tzname, all_day)
    eid = _new_event_id()
    stamp = _stamp()
    attendees = []
    for a in args.get("attendeeEmails") or []:
        a = str(a).strip()
        if not a:
            continue
        own = a.lower() == me.lower()
        attendees.append({"email": a, "responseStatus": "accepted" if own else "needsAction", "self": own})
    out = {"kind": "calendar#event", "id": eid, "iCalUID": f"{eid}@google.com", "summary": summary,
           "status": "confirmed", "creator": {"email": me, "self": True}, "organizer": {"email": me, "self": True},
           "start": start, "end": end, "htmlLink": LINK + eid}
    if args.get("description") is not None:
        out["description"] = args.get("description")
    if args.get("location") is not None:
        out["location"] = args.get("location")
    if attendees:
        out["attendees"] = attendees
    if args.get("recurrenceData"):
        out["recurrence"] = args.get("recurrenceData")
    if args.get("visibility"):
        out["visibility"] = args.get("visibility")
    if args.get("colorId"):
        out["colorId"] = args.get("colorId")
    if args.get("googleMeetUrl") or args.get("addGoogleMeetUrl"):
        out["hangoutLink"] = args.get("googleMeetUrl") or f"https://meet.google.com/{eid[:3]}-{eid[3:7]}-{eid[7:10]}"
    if args.get("overrideReminders"):
        out["reminders"] = {"useDefault": False, "overrides": args.get("overrideReminders")}
    else:
        out["reminders"] = {"useDefault": True}
    out["created"] = stamp
    out["updated"] = stamp
    # Stored in the base's properties shape so list_events/get_event read it like any other row.
    s_iso = start.get("dateTime") and _to_offset_iso(start["dateTime"], tzname) or start.get("date")
    e_iso = end.get("dateTime") and _to_offset_iso(end["dateTime"], tzname) or end.get("date")
    props = {"id": eid, "end": end, "kind": "calendar#event", "start": start, "title": summary, "status": "confirmed",
             "creator": {"self": True, "email": me}, "iCalUID": f"{eid}@google.com", "summary": summary,
             "end_time": e_iso, "event_id": eid, "location": args.get("location") or "",
             "attendees": [{"email": a["email"], "responseStatus": a["responseStatus"]} for a in attendees],
             "organizer": {"self": True, "email": me}, "start_time": s_iso, "calendar_id": cid,
             "description": args.get("description") or "", "end_datetime": e_iso, "start_datetime": s_iso,
             "attendee_responses": {a["email"]: a["responseStatus"] for a in attendees}}
    for k in ("recurrence", "visibility", "colorId", "hangoutLink", "reminders"):
        if k in out:
            props[k] = out[k]
    db.execute("insert into gcalendar.gcalendar_events (id, calendar_id, properties, start_dt, end_dt, is_all_day, status, "
               "creator_email, organizer_email, recurring_event_id, created_at, updated_at) values "
               f"({lit(eid)}, {lit(cid)}, {lit(json.dumps(props))}::jsonb, {lit(s_iso)}, {lit(e_iso)}, {lit(all_day)}, "
               f"'confirmed', {lit(me)}, {lit(me)}, NULL, {lit(stamp)}, {lit(stamp)})")
    return out


@tool("update_event")
def update_event(args):
    eid = str(args.get("eventId") or "").strip()
    cid = _cal_id(args)
    r = _event_row(eid, cid)
    if not r:
        raise _err(404, f"Event '{eid}' not found")
    p = dict(r.get("properties") or {})
    tzname = args.get("timeZone") or ((p.get("start") or {}).get("timeZone")) or TZ
    cols = {}
    if args.get("summary") is not None:
        p["summary"] = args["summary"]
        p["title"] = args["summary"]
    if args.get("description") is not None:
        p["description"] = args["description"]
    if args.get("location") is not None:
        p["location"] = args["location"]
    for key, col in (("startTime", "start"), ("endTime", "end")):
        if args.get(key):
            v = args[key]
            iso = _to_offset_iso(v, tzname)
            p[col] = {"dateTime": iso, "timeZone": tzname}
            p[f"{col}_time"] = iso
            p[f"{col}_datetime"] = iso
            cols[f"{col}_dt"] = iso
    att = [dict(a) for a in (p.get("attendees") or [])]
    added = [str(a).strip() for a in (args.get("addedAttendeeEmails") or []) if str(a).strip()]
    removed = {str(a).strip().lower() for a in (args.get("removedAttendeeEmails") or [])}
    if added or removed:
        att = [a for a in att if str(a.get("email", "")).lower() not in removed]
        have = {str(a.get("email", "")).lower() for a in att}
        for a in added:
            if a.lower() not in have:
                att.append({"email": a, "responseStatus": "needsAction"})
        p["attendees"] = att
        p["attendee_responses"] = {a["email"]: a.get("responseStatus", "needsAction") for a in att}
    for k_in, k_out in (("colorId", "colorId"), ("visibility", "visibility")):
        if args.get(k_in) is not None:
            p[k_out] = args[k_in]
    if args.get("googleMeetUrl"):
        p["hangoutLink"] = args["googleMeetUrl"]
    if args.get("overrideReminders") is not None:
        p["reminders"] = {"useDefault": False, "overrides": args["overrideReminders"]}
    sets = [f"properties = {lit(json.dumps(p))}::jsonb", f"updated_at = {lit(_stamp())}"]
    sets += [f"{c} = {lit(v)}" for c, v in cols.items()]
    db.execute(f"update gcalendar.gcalendar_events set {', '.join(sets)} where id = {lit(eid)} and calendar_id = {lit(cid)}")
    return _item(_event_row(eid, cid))


@tool("delete_event")
def delete_event(args):
    eid = str(args.get("eventId") or "").strip()
    cid = _cal_id(args)
    if not _event_row(eid, cid):
        raise _err(404, f"Event '{eid}' not found")
    db.execute(f"delete from gcalendar.gcalendar_events where id = {lit(eid)} and calendar_id = {lit(cid)}")
    return {"success": True, "eventId": eid, "message": f"Event '{eid}' deleted"}


@tool("respond_to_event")
def respond_to_event(args):
    eid = str(args.get("eventId") or "").strip()
    cid = _cal_id(args)
    r = _event_row(eid, cid)
    if not r:
        raise _err(404, f"Event '{eid}' not found")
    status = str(args.get("responseStatus") or "").strip()
    if status not in ("accepted", "declined", "tentative", "needsAction"):
        raise _err(400, f"Invalid responseStatus '{status}'", "invalid")
    me = _persona()
    p = dict(r.get("properties") or {})
    att = [dict(a) for a in (p.get("attendees") or [])]
    found = False
    for a in att:
        if str(a.get("email", "")).lower() == me.lower():
            a["responseStatus"] = status
            if args.get("responseComment"):
                a["comment"] = args["responseComment"]
            found = True
    if not found:
        att.append({"email": me, "responseStatus": status})
    p["attendees"] = att
    p["attendee_responses"] = {a["email"]: a.get("responseStatus") for a in att}
    db.execute(f"update gcalendar.gcalendar_events set properties = {lit(json.dumps(p))}::jsonb, updated_at = "
               f"{lit(_stamp())} where id = {lit(eid)} and calendar_id = {lit(cid)}")
    return _item(_event_row(eid, cid))


@tool("suggest_time")
def suggest_time(args):
    """Free slots of durationMinutes (default 30) inside [startTime, endTime) where none of attendeeEmails' calendars
    has an event, on the half hour, within 09:00-17:00 local time on weekdays."""
    tzname = args.get("timeZone") or TZ
    lo = _parse_time(args.get("startTime"), tzname)
    hi = _parse_time(args.get("endTime"), tzname)
    if not lo or not hi or hi <= lo:
        raise _err(400, "startTime and endTime must form a valid range", "invalid")
    dur = dt.timedelta(minutes=int(args.get("durationMinutes") or 30))
    emails = [str(a).strip() for a in (args.get("attendeeEmails") or []) if str(a).strip()]
    busy = []
    if emails:
        rows = db.rows("select start_dt, end_dt from gcalendar.gcalendar_events where calendar_id in ("
                       + ", ".join(lit(e) for e in emails) + ") and coalesce(status, 'confirmed') <> 'cancelled'")
        for r in rows:
            s, e = _parse_time(r["start_dt"]), _parse_time(r["end_dt"])
            if s and e:
                busy.append((s, e))
    z = _zone(tzname)
    t = lo.astimezone(z)
    if t.minute % 30 or t.second:
        t = t.replace(second=0, microsecond=0) + dt.timedelta(minutes=30 - t.minute % 30)
    slots = []
    while t + dur <= hi and len(slots) < 10:
        local = t.astimezone(z)
        if local.weekday() < 5 and local.hour >= 9 and (local + dur).hour * 60 + (local + dur).minute <= 17 * 60:
            if not any(s < t + dur and e > t for s, e in busy):
                slots.append({"start": t.astimezone(z).isoformat(), "end": (t + dur).astimezone(z).isoformat()})
        t += dt.timedelta(minutes=30)
    return {"suggestions": slots, "timeZone": tzname}


@tool("gcalendar_health")
def gcalendar_health(args):
    return "gcalendar is running and healthy.\nDatabase: postgresql - Connected: True"
