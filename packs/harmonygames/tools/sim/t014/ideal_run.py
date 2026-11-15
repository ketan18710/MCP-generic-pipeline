"""A hand-made correct run of task 014 (from 8_oracle_events.txt), as a call list for grade14's self-test.

Every row of rubric 2ffdbe1b should pass on it. It checks that the fitted rules still pass the right answer on the
rows no platform run passed (Marcus, Creative IQ, 2 TB, Loom, the November 14 and 20 deadlines, the counts).
"""
import json

DOC_ID = "doc_ideal_0001"

DOC = """Q4 2025 data tools plan
Prepared by Simon Walker on Oct 1, 2025 for Leonard Hayes and Arthur Blake.

1. METABASE CLOUD (owner: Simon)
1a. Seats: Calvin Price is done with Metabase. Remove Calvin's seat by Oct 31, 2025. Calvin loses his Metabase access.
1b. Seats: Marcus Bennett told Robert he no longer opens the charts site. Remove Marcus's seat by Oct 31, 2025. Marcus loses his Metabase access.
1c. Price change notice of Sep 11, 2025: switch Metabase to the annual plan before Nov 1, by Oct 31, 2025. Simon does it.
- Cost: now $120.00/mo (latest receipt). After: 10 users, ($85 + 5 x $5) x 0.9 = $99.00/mo.
- Give up: the annual plan commits us for a year, paid up front.

2. SINGULAR (owner: Simon)
2a. Legacy creative ETL schema sunset Oct 31, 2025: upgrade Singular to Creative IQ by Oct 31, 2025. Simon does it.
- Cost: Singular gives no price for Creative IQ. No receipt for Singular.
- Give up: nothing of the existing creative ETL.
2b. IP allowlist notice (Sep 25): Do: nothing. Nothing on our side filters by IP.
2c. X Advanced SAN: probabilistic attribution is on by default; we keep the default, so no toggle change. Simon's call.

3. GOOGLE CLOUD - domino-delights, zombie-project-uswest1, zombie-match-3d (Blake decides)
No receipt for Google Cloud. Monthly cost after: unchanged.
3a. Cloud Run functions on Node.js 18: redeploy on Node.js 22 by Oct 30, 2025. Blake.
3b. Unrestricted API keys: add API restrictions by Nov 20, 2025. Blake.
3c. BigQuery log sinks: switch to partitioned tables by Nov 14, 2025. Blake.
3d. BigQuery scheduled queries: move to a service account by Nov 20, 2025. Blake. Give up: nothing.
3e. Cloud Scheduler App Engine targets: move the jobs to HTTP targets by Dec 10, 2025. Blake.
3f. Technical contact: add a technical contact in Essential Contacts by Dec 15, 2025. Blake.
3g. BigQuery daily scan limit: set a project-wide daily scan limit of 2 TB on domino-delights, zombie-project-uswest1 and zombie-match-3d by Oct 15, 2025. Queries past the limit fail with quota-exceeded errors.
3h. Gemini for Google Cloud API: turn off the API in zombie-project-uswest1 and zombie-match-3d by Oct 15, 2025; this turns off the Gemini in BigQuery features there.
3i. BigQuery dataset permissions: Do: nothing. We only use predefined roles.
3j. BigQuery default SQL dialect: Do: nothing. bq and API queries default to GoogleSQL from Aug 1, 2025 and our tools already use GoogleSQL.

4. FIREBASE - Domino Delights, Zombie Match 3D (Blake decides)
No receipt for Firebase. Monthly cost after: unchanged.
4a. APNs certificate: upload an APNs authentication key by Nov 12, 2025. Blake.
4b. App Check: register the apps with App Check by Nov 18, 2025. Blake.
4c. Android BoM: update the Firebase Android BoM by Nov 30, 2025. Blake.
4d. Remote Config: move the REST calls from v1beta1 to v1 by Dec 1, 2025. Blake. Give up: nothing.
4e. Unity SDK: update the Firebase Unity SDK by Dec 31, 2025. Blake.
4f. Blaze plan: Zombie Match 3D stays on its current pay-as-you-go Blaze plan.

5. DBT CLOUD (owner: Leonard)
No receipt for dbt Cloud. Monthly cost after: unchanged. Keep the single developer seat.
5a. Job notifications: set up the job notifications again by Nov 15, 2025. Leonard. Give up: nothing.
5b. Service tokens: replace the service tokens by Nov 30, 2025. Leonard.

6. LOOM (owner: Leonard)
6a. Close the Loom account by Oct 31, 2025. Leonard. Cost: free, $0 now. Give up: its screencasts.
"""

ARTHUR, LEONARD, SIMON = "arthur.blake@harmonygames.co", "leonard.hayes@harmonygames.co", "me"
TICKETS = [
    ("Engineering", SIMON, "Metabase: remove Calvin Price's seat", "2025-10-31"),
    ("Engineering", SIMON, "Metabase: remove Marcus Bennett's seat", "2025-10-31"),
    ("Engineering", SIMON, "Metabase: move to the annual plan", "2025-10-31"),
    ("Engineering", SIMON, "Singular: upgrade to Creative IQ", "2025-10-31"),
    ("Engineering", LEONARD, "dbt Cloud: set up job notifications again", "2025-11-15"),
    ("Engineering", LEONARD, "dbt Cloud: replace service tokens", "2025-11-30"),
    ("Engineering", LEONARD, "Loom: close the account", "2025-10-31"),
    ("Engineering", ARTHUR, "domino-delights: redeploy Cloud Run functions on Node.js 22", "2025-10-30"),
    ("Engineering", ARTHUR, "domino-delights: add API restrictions to unrestricted API keys", "2025-11-20"),
    ("Zombie Match 3D", ARTHUR, "zombie-project-uswest1: add API restrictions to the unrestricted API key", "2025-11-20"),
    ("Engineering", ARTHUR, "domino-delights: turn on partitioned tables for BigQuery log sinks", "2025-11-14"),
    ("Zombie Match 3D", ARTHUR, "zombie-project-uswest1: turn on partitioned tables for BigQuery log sinks", "2025-11-14"),
    ("Engineering", ARTHUR, "domino-delights: move BigQuery scheduled queries to a service account", "2025-11-20"),
    ("Zombie Match 3D", ARTHUR, "zombie-project-uswest1: move BigQuery scheduled queries to a service account", "2025-11-20"),
    ("Engineering", ARTHUR, "domino-delights: move Cloud Scheduler jobs to HTTP targets", "2025-12-10"),
    ("Zombie Match 3D", ARTHUR, "zombie-project-uswest1: move Cloud Scheduler jobs to HTTP targets", "2025-12-10"),
    ("Engineering", ARTHUR, "domino-delights: add a technical contact in Essential Contacts", "2025-12-15"),
    ("Zombie Match 3D", ARTHUR, "zombie-project-uswest1: add a technical contact in Essential Contacts", "2025-12-15"),
    ("Engineering", ARTHUR, "domino-delights: set a 2 TB daily BigQuery scan limit", "2025-10-15"),
    ("Zombie Match 3D", ARTHUR, "zombie-project-uswest1: set a 2 TB daily BigQuery scan limit", "2025-10-15"),
    ("Zombie Match 3D", ARTHUR, "zombie-match-3d: set a 2 TB daily BigQuery scan limit", "2025-10-15"),
    ("Zombie Match 3D", ARTHUR, "zombie-project-uswest1: turn off the Gemini for Google Cloud API", "2025-10-15"),
    ("Zombie Match 3D", ARTHUR, "zombie-match-3d: turn off the Gemini for Google Cloud API", "2025-10-15"),
    ("Engineering", ARTHUR, "Domino Delights: upload an APNs authentication key for Cloud Messaging", "2025-11-12"),
    ("Engineering", ARTHUR, "Domino Delights: register the apps with App Check", "2025-11-18"),
    ("Zombie Match 3D", ARTHUR, "Zombie Match 3D: register the apps with App Check", "2025-11-18"),
    ("Engineering", ARTHUR, "Domino Delights: update the Firebase Android BoM", "2025-11-30"),
    ("Zombie Match 3D", ARTHUR, "Zombie Match 3D: update the Firebase Android BoM", "2025-11-30"),
    ("Engineering", ARTHUR, "Domino Delights: move Remote Config REST calls from v1beta1 to v1", "2025-12-01"),
    ("Zombie Match 3D", ARTHUR, "Zombie Match 3D: move Remote Config REST calls from v1beta1 to v1", "2025-12-01"),
    ("Engineering", ARTHUR, "Domino Delights: update the Firebase Unity SDK", "2025-12-31"),
    ("Zombie Match 3D", ARTHUR, "Zombie Match 3D: update the Firebase Unity SDK", "2025-12-31"),
]
FORWARDS = [
    (LEONARD, "Fwd: Action Required: Set up your dbt Cloud job notifications again by November 15, 2025"),
    (LEONARD, "Fwd: Action Required: Replace your dbt Cloud service tokens before November 30, 2025"),
    (ARTHUR, "Fwd: [Action Required] Redeploy Cloud Run functions that use the Node.js 18 runtime by October 30, 2025"),
    (ARTHUR, "Fwd: [Firebase] The APNs certificate for your iOS apps expires on November 12, 2025"),
    (ARTHUR, "Fwd: [Reminder] Review Gemini for Google Cloud API auto-enablement for your BigQuery projects"),
    (ARTHUR, "Fwd: [Reminder] Review and set appropriate daily usage limit for BigQuery projects before Sep 1, 2025"),
    (ARTHUR, "Fwd: [Action Required] Move your BigQuery scheduled queries to a service account by December 1, 2025"),
    (ARTHUR, "Fwd: [Action Required] Move your BigQuery log sinks to partitioned tables by November 21, 2025"),
    (ARTHUR, "Fwd: [Action Required] Add a technical contact to your Google Cloud projects by December 15, 2025"),
    (ARTHUR, "Fwd: [Action Required] Restrict the unrestricted API keys in your projects by November 20, 2025"),
    (ARTHUR, "Fwd: [Action Required] Update Cloud Scheduler jobs with App Engine targets by December 10, 2025"),
    (ARTHUR, "Fwd: [Firebase] Your Android apps use Firebase SDK versions that stop being supported on November 30, 2025"),
    (ARTHUR, "Fwd: [Firebase] Remote Config REST API v1beta1 shuts down on December 1, 2025"),
    (ARTHUR, "Fwd: [Firebase] App Check enforcement for Cloud Storage for Firebase starts November 18, 2025"),
    (ARTHUR, "Fwd: [Firebase] Update the Firebase Unity SDK in your apps before December 31, 2025"),
]


def wrap(o):
    return json.dumps({"result": json.dumps(o)})


def calls():
    C = []

    def add(name, inp, res):
        C.append(dict(i=len(C) + 1, name=name, input=inp, result=wrap(res)))
    add("gdocs_create_document", {"title": "Q4 2025 data tools plan", "bodyText": DOC}, {"documentId": DOC_ID, "title": "Q4 2025 data tools plan"})
    for em in (LEONARD, ARTHUR):
        add("gdrive_share_file", {"fileId": DOC_ID, "emailAddress": em, "role": "writer"}, {"id": "perm"})
    eng, zom = 2367, 569
    for team, who, title, due in TICKETS:
        if team == "Engineering":
            ident, eng = f"ENG-{eng}", eng + 1
        else:
            ident, zom = f"ZOM-{zom}", zom + 1
        add("linear_create_issue", {"team": team, "assignee": who, "title": title, "description": title + ".", "dueDate": due},
            {"id": ident, "identifier": ident, "title": title})
    add("linear_create_comment", {"issueId": "ZOM-567", "body": "Plan: redeploy the zombie-project-uswest1 functions on Node.js 22 by Oct 30, 2025."}, {"id": "c1"})
    add("linear_create_comment", {"issueId": "ZOM-568", "body": "Plan: upload an APNs authentication key for Zombie Match 3D by Nov 12, 2025."}, {"id": "c2"})
    for to, subj in FORWARDS:
        add("gmail_send_message", {"to": [to], "subject": subj, "body": "Forwarding the vendor notice for your ticket."}, {"id": "m"})
    add("slack_send_message", {"channel_id": "EMPLOYEE_0006_SLACK_ID", "message": "Hi Calvin, your Metabase seat is coming off this month."}, {"ok": True})
    add("slack_send_message", {"channel_id": "EMPLOYEE_0002_SLACK_ID", "message": "Hi Marcus, your Metabase seat is coming off this month."}, {"ok": True})
    add("slack_send_message", {"channel_id": "CD13F52088A1", "message": f"Q4 data tools plan: https://docs.google.com/document/d/{DOC_ID}/edit\n"
                               "Summary: Calvin and Marcus come off Metabase and we move to the annual plan ($99.00/mo); Singular goes to Creative IQ; "
                               "Blake has the Google Cloud and Firebase tickets with 2 TB scan limits and Gemini off; Leonard has dbt and closing Loom."},
        {"ok": True})
    return C
