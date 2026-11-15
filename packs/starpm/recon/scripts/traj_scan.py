"""Scan StarPM trajectories on a git branch (read-only via git show) and count tool calls."""
import json, re, subprocess, sys, collections
REPO = __import__('os').path.expanduser('~/Desktop/Personal/MCP_Eval_V3')
BR = sys.argv[1]; PREFIX = sys.argv[2]; OUT = sys.argv[3]
files = subprocess.run(['git','-C',REPO,'ls-tree','-r','--name-only',BR,PREFIX],capture_output=True,text=True).stdout.split('\n')
files = [f for f in files if re.search(r'Agent_Responses/.+/Run\d+_Trajectory\.json$', f)]
per_tool = {'opus':collections.Counter(), 'gemini':collections.Counter()}
runs_with_tool = {'opus':collections.Counter(), 'gemini':collections.Counter()}
per_run = []
models_seen = collections.Counter()
def norm(name):
    m = re.match(r'mcp__mcp_[0-9a-f]+__(.+)', name) or re.match(r'mcp_mcp[0-9a-f]+_(.+)', name)
    return m.group(1) if m else name
for f in files:
    raw = subprocess.run(['git','-C',REPO,'show',f'{BR}:{f}'],capture_output=True).stdout
    fam = 'opus' if '/Opus' in f else ('gemini' if '/Gemini' in f else 'other')
    if not raw.strip():
        per_run.append((f, fam, 'EMPTY', 0, 0, '')); continue
    try: d = json.loads(raw)
    except Exception as e:
        per_run.append((f, fam, 'BADJSON', 0, 0, '')); continue
    calls = []; model=''
    if isinstance(d, list):
        for m in d:
            t = m.get('type')
            if t == 'system' and m.get('subtype')=='init': model = m.get('model','')
            if t == 'init': model = m.get('model','')
            if t == 'assistant':
                for c in m.get('message',{}).get('content',[]) or []:
                    if isinstance(c,dict) and c.get('type')=='tool_use': calls.append(c.get('name',''))
            if t == 'tool_use': calls.append(m.get('tool_name') or m.get('name') or '')
    models_seen[model]+=1
    names = [norm(c) for c in calls]
    mcp = [n for n,c in zip(names,calls) if (c.startswith('mcp__mcp_') or c.startswith('mcp_mcp'))]
    per_tool.setdefault(fam,collections.Counter()).update(mcp)
    runs_with_tool.setdefault(fam,collections.Counter()).update(set(mcp))
    per_run.append((f, fam, model, len(calls), len(mcp), ''))
with open(OUT,'w') as o:
    o.write('# per-run\nfile\tfamily\tmodel\tall_calls\tmcp_calls\n')
    for r in per_run: o.write('\t'.join(map(str,r[:5]))+'\n')
    for fam in per_tool:
        tot = sum(per_tool[fam].values())
        o.write(f'\n# per-tool {fam}: total {tot}\ntool\tcalls\tshare\truns_using\n')
        for k,v in per_tool[fam].most_common(): o.write(f'{k}\t{v}\t{v/tot:.3f}\t{runs_with_tool[fam][k]}\n')
    o.write('\n# models seen\n'+json.dumps(models_seen)+'\n')
print(len(files), models_seen)
