"""Calendar tools (MoveOps, Scale agent-env mock: calendar_*), over calendar.events.

MoveOps' calendar.events is EMPTY and has NO columns in the export, and no saved MoveOps run (42 runs, the golden
corpora and the 7 trajectory folders) ever called a calendar tool, so nothing here is measured. The read tools return
an empty result in the envelope the sibling MoveOps services use ({"<records>": [...], "next_cursor": null}, as
email_search_emails and contacts_search_contacts do); that envelope is INFERRED by analogy, not recorded. A lookup by
id returns a not-found result in the email service's {"error", "message"} form, also inferred.
Writes (add/edit/delete/respond) are not registered: the table has no columns to store an event in.
Defaults from 6_Server_Tools_Details.json: get_calendar_events_from_to offset 0, limit 10; show_data offset 0, limit 100.
"""
from registry import tool


def _empty():
    return {"events": [], "next_cursor": None}


@tool("calendar_get_calendar_events_from_to")
def calendar_get_calendar_events_from_to(args):
    return _empty()


@tool("calendar_read_today_calendar_events")
def calendar_read_today_calendar_events(args):
    return _empty()


@tool("calendar_get_calendar_events_by_tag")
def calendar_get_calendar_events_by_tag(args):
    return _empty()


@tool("calendar_search_events")
def calendar_search_events(args):
    return _empty()


@tool("calendar_show_data")
def calendar_show_data(args):
    return _empty()


@tool("calendar_get_all_tags")
def calendar_get_all_tags(args):
    return {"tags": []}


@tool("calendar_get_calendar_event")
def calendar_get_calendar_event(args):
    eid = str(args.get("event_id") or "")
    return {"error": "event_not_found", "message": f"Event {eid} not found"}


@tool("calendar_health")
def calendar_health(args):
    return "calendar is running and healthy."
