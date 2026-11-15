"""Count platform verifier cells (rubric x run decisions) in 8_Verifier_Fails*.txt on a branch, read-only via git show."""
import subprocess, re, sys, collections
REPO=__import__('os').path.expanduser('~/Desktop/Personal/MCP_Eval_V3')
BR=sys.argv[1]; PREFIX=sys.argv[2]
files=subprocess.run(['git','-C',REPO,'ls-tree','-r','--name-only',BR,PREFIX],capture_output=True,text=True).stdout.split('\n')
files=[f for f in files if re.search(r'/8_Verifier_Fails[^/]*\.txt$',f)]
tot=collections.Counter(); per=[]
for f in files:
    t=subprocess.run(['git','-C',REPO,'show',f'{BR}:{f}'],capture_output=True,text=True).stdout
    runs=len(re.findall(r'^Run #\d+',t,re.M))
    p=len(re.findall(r'\tPass\t',t)); fl=len(re.findall(r'\tFail\t',t))
    scores=re.findall(r'^(\d+)/(\d+) criteria passed',t,re.M)
    per.append((f,runs,p,fl,';'.join(f'{a}/{b}' for a,b in scores)))
    tot['files']+=1; tot['runs']+=runs; tot['pass']+=p; tot['fail']+=fl
print('file\truns\tpass_cells\tfail_cells\trun_scores')
for r in per: print('\t'.join(map(str,r)))
print('# TOTAL', dict(tot))
