#!/usr/bin/env python3
"""MoveOps tool names, parameters and write list from the platform catalog and the saved Opus trajectories (stdlib only).

  python3 packs/moveops/tools/build_catalog.py

Reads (read only, git show) every Previous_Tasks/moveops/<task>/Agent_Responses/Run*_Trajectory.json on moveops-main,
saves a copy under universe/data/trajectories/<task>/, and writes
- sim/observed_schema.json: {"tools": the init list's universe-server tools (prefix mcp__mcp_<hex>__ stripped; the
  peeragentsmcp server's peer_* tools dropped), "observed_params": params the runs passed};
- sim/tool_catalog_flat.json: 6_Server_Tools_Details.json flattened to [{name, server, parameters, description}], each
  catalog name mapped to its init name (the catalog drops the service prefix on some tools: Slack "channels_list" is
  "slack_channels_list", Email "list_emails" is "email_list_emails");
- sim/write_tools.json: the write tools, by verb token;
- universe/data/tool_call_freq.tsv: calls per tool over all saved runs.
"""
import collections, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import load_universe as lu  # noqa: E402

SIM = os.path.join(PACK, "sim")
TRAJ = os.path.join(lu.DATA, "trajectories")
RX = re.compile(r"^mcp__mcp_[0-9a-f]{8}__(.+)$")
WRITE_VERBS = {"create", "update", "delete", "send", "add", "edit", "move", "reply", "forward", "set", "respond",
               "remove", "schedule"}
SERVICE_KEY = {"Slack MCP": "slack", "Email MCP": "email", "Linear MCP": "linear", "Contacts MCP": "contacts",
               "Calendar MCP": "calendar", "Airtable MCP": "airtable", "CRM MCP": "crm", "Quickbooks MCP": "quickbooks"}


def main():
    tasks = [n.split("/")[-1] for n in subprocess.run(
        ["git", "-C", lu.REPO, "ls-tree", "--name-only", lu.DEFAULT_REF, lu.TASKS_PATH + "/"],
        capture_output=True, text=True, check=True).stdout.split()]
    names, freq, params, runs = None, collections.Counter(), collections.defaultdict(dict), 0
    for t in tasks:
        for _, f in lu.git_ls(lu.DEFAULT_REF, f"{lu.TASKS_PATH}/{t}/Agent_Responses"):
            if not f.endswith("_Trajectory.json"):
                continue
            raw = lu.git_show(lu.DEFAULT_REF, f)
            if not raw or not raw.strip():
                continue
            local = os.path.join(TRAJ, t, os.path.basename(f))
            os.makedirs(os.path.dirname(local), exist_ok=True)
            open(local, "w").write(raw)
            traj = json.loads(raw)
            runs += 1
            for e in traj:
                if e.get("type") == "system" and e.get("subtype") == "init":
                    n = [RX.match(x).group(1) for x in e.get("tools", []) if RX.match(x)]
                    names = sorted(set(names or []) | set(n))  # union over runs: init lists differ between runs
                if e.get("type") == "assistant":
                    for x in e["message"].get("content", []):
                        if x.get("type") == "tool_use" and RX.match(x["name"]):
                            tn = RX.match(x["name"]).group(1)
                            freq[tn] += 1
                            for k, v in (x.get("input") or {}).items():
                                p = params[tn].setdefault(k, {"count": 0, "type": type(v).__name__})
                                p["count"] += 1
    names = sorted(names)
    cat = json.load(open(os.path.join(lu.UNI, "6_Server_Tools_Details.json")))
    flat, unmapped = [], []
    for s in cat["servers"]:
        svc = SERVICE_KEY[s["name"]]
        for x in s["tools"]:
            n = x["name"] if x["name"].startswith(svc + "_") else f"{svc}_{x['name']}"
            if n not in names:
                unmapped.append(x["name"])
            ps = {p["name"]: {"required": "required" if p.get("required") else "optional",
                              "type": p.get("type", "string") + (" | null" if p.get("nullable") else "")}
                  for p in x.get("parameters", [])}
            flat.append({"name": n, "server": svc, "parameters": ps, "description": x.get("description", "")})
    json.dump(flat, open(os.path.join(SIM, "tool_catalog_flat.json"), "w"), indent=1)
    obs = {"source": f"moveops-main {lu.TASKS_PATH} Opus run init tool lists (universe server only, prefix stripped) "
                     f"+ params passed by {runs} runs", "tools": names, "observed_params": params}
    json.dump(obs, open(os.path.join(SIM, "observed_schema.json"), "w"), indent=1)
    w = sorted(n for n in names if set(re.split(r"[_-]", n)) & WRITE_VERBS)
    json.dump({"source": "observed_schema.json names with a write verb token", "rule": sorted(WRITE_VERBS),
               "count": len(w), "write_tools": w}, open(os.path.join(SIM, "write_tools.json"), "w"), indent=1)
    with open(os.path.join(lu.DATA, "tool_call_freq.tsv"), "w") as f:
        f.write("tool\tcalls\tin_catalog\n")
        for n, c in freq.most_common():
            f.write(f"{n}\t{c}\t{'yes' if any(x['name'] == n for x in flat) else 'no'}\n")
    print(f"{runs} runs; {len(names)} tool names; catalog {len(flat)} tools ({len(unmapped)} not in init: {unmapped}); "
          f"{len(w)} write tools; {len(freq)} tools called, {sum(freq.values())} calls")


if __name__ == "__main__":
    main()
