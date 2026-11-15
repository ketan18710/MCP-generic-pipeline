"""Characterise recorded StarPM tool-output shapes per tool from Opus trajectories (read-only via git show)."""
import json, re, subprocess, collections, sys
REPO=__import__('os').path.expanduser('~/Desktop/Personal/MCP_Eval_V3'); BR='v4-StarPM'
files=subprocess.run(['git','-C',REPO,'ls-tree','-r','--name-only',BR,'Previous_Tasks/starpm'],capture_output=True,text=True).stdout.split()
files=[f for f in files if re.search(r'Agent_Responses/Opus/Run\d+_Trajectory\.json$',f)]
shape=collections.defaultdict(collections.Counter); servers=collections.Counter(); errs=collections.Counter(); sample={}
for f in files:
    d=json.loads(subprocess.run(['git','-C',REPO,'show',f'{BR}:{f}'],capture_output=True).stdout)
    names={}
    for m in d:
        if m.get('type')=='system' and m.get('subtype')=='init':
            for s in m.get('mcp_servers',[]): servers[s['name']]+=1
        if m.get('type')=='assistant':
            for x in m['message'].get('content',[]):
                if x.get('type')=='tool_use' and x['name'].startswith('mcp__mcp_'): names[x['id']]=x['name'].split('__',2)[2]
        if m.get('type')=='user' and isinstance(m['message'].get('content'),list):
            for x in m['message']['content']:
                if x.get('type')!='tool_result' or x.get('tool_use_id') not in names: continue
                n=names[x['tool_use_id']]; c=x.get('content')
                if isinstance(c,list): c=''.join(y.get('text','') for y in c if isinstance(y,dict))
                c=c or ''
                if x.get('is_error'): errs[n]+=1
                k='empty'
                try:
                    o=json.loads(c)
                    if isinstance(o,dict):
                        k='json{'+','.join(sorted(o.keys())[:6])+'}'
                        v=o.get('result') if 'result' in o else (o.get('results') if 'results' in o else None)
                        if isinstance(v,str): k+=(':md' if v.lstrip().startswith('#') else (':jsonstr' if v.lstrip()[:1] in '[{' else ':text'))
                    else: k='json'+type(o).__name__
                except Exception:
                    k='text:'+('md' if c.lstrip().startswith('#') else c.strip()[:25].replace('\n',' '))
                shape[n][k]+=1
                if n not in sample: sample[n]=c[:400]
out=open(sys.argv[1],'w')
out.write('# StarPM recorded tool-output shapes (Opus 4.8 runs, v4-StarPM Previous_Tasks/starpm)\n# mcp server names seen: '+json.dumps(servers)+'\n\n')
for n in sorted(shape, key=lambda k:-sum(shape[k].values())):
    out.write(f'{n}\t{sum(shape[n].values())}\terrors={errs[n]}\t'+'; '.join(f'{k} x{v}' for k,v in shape[n].most_common(3))+'\n')
out.write('\n# one sample per tool (first 400 chars)\n')
for n in sorted(sample): out.write(f'\n## {n}\n{sample[n]}\n')
print(len(files), len(servers))
