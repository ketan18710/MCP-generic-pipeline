"""Build observed_schema.json (tools offered in run init + params passed) and a flat catalog, from StarPM runs (read-only)."""
import json, re, subprocess, collections, sys
REPO=__import__('os').path.expanduser('~/Desktop/Personal/MCP_Eval_V3'); BR='v4-StarPM'; OUT=sys.argv[1]
files=subprocess.run(['git','-C',REPO,'ls-tree','-r','--name-only',BR,'Previous_Tasks/starpm'],capture_output=True,text=True).stdout.split()
files=[f for f in files if re.search(r'Agent_Responses/(Opus|Gemini)/Run\d+_Trajectory\.json$',f)]
offered=collections.Counter(); params=collections.defaultdict(dict)
def norm(n):
    m=re.match(r'mcp__mcp_[0-9a-f]+__(.+)',n) or re.match(r'mcp_mcp[0-9a-f]+_(.+)',n)
    return m.group(1) if m else None
def tname(v):
    return {str:'str',int:'int',float:'float',bool:'bool',list:'list',dict:'dict',type(None):'NoneType'}.get(type(v),'str')
nopus=0
for f in files:
    d=json.loads(subprocess.run(['git','-C',REPO,'show',f'{BR}:{f}'],capture_output=True).stdout)
    for m in d:
        if m.get('type')=='system' and m.get('subtype')=='init':
            nopus+=1
            for t in m.get('tools',[]):
                n=norm(t)
                if n: offered[n]+=1
        calls=[]
        if m.get('type')=='assistant':
            calls=[(x['name'],x.get('input') or {}) for x in m['message'].get('content',[]) if x.get('type')=='tool_use']
        if m.get('type')=='tool_use': calls=[(m.get('tool_name',''),m.get('parameters') or {})]
        for n,inp in calls:
            s=norm(n)
            if not s or not isinstance(inp,dict): continue
            for k,v in inp.items():
                e=params[s].setdefault(k,{'count':0,'type':tname(v)}); e['count']+=1
cat=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '7_Server_Tools_Details.json')))
flat=[]; catnames=set()
for srv in cat['servers']:
    for t in srv['tools']:
        flat.append({'name':t['name'],'server':srv['name'],'parameters':t.get('parameters') or {},'description':t.get('description','')}); catnames.add(t['name'])
json.dump(flat,open(OUT+'/tool_catalog_flat.json','w'),indent=1)
tools=sorted(offered)
json.dump({'source':'v4-StarPM Previous_Tasks/starpm Opus run init tool lists (MCP tools only, server prefix mcp__mcp_<hex>__ stripped) + params passed by Opus and Gemini runs',
           'opus_runs_with_init':nopus,'tools':tools,'observed_params':{k:params[k] for k in sorted(params)}},open(OUT+'/observed_schema.json','w'),indent=1)
off=set(tools)
print('offered',len(off),'catalog',len(catnames),'offered-not-in-catalog',sorted(off-catnames)[:40],'catalog-not-offered',sorted(catnames-off)[:40])
print('called-not-offered', sorted(set(params)-off))
