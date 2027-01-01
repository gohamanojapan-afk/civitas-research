from pathlib import Path
p=Path(__file__).resolve().parent
s=(p.parent/'subtree_policy/civitas_subtree_policy.py').read_text()
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
change('def select_target(owner,a,base,extra,hierarchy,submission_ratio=SUBMISSION_RATIO,asked=None):','def select_target(owner,a,base,extra,hierarchy,submission_ratio=SUBMISSION_RATIO):')
change('    """Exhaust eligible diplomacy first, then nearest eligible battle.\n    Weakness = distance-adjusted combined defending strength.\n    Use reachable borders of the attacker and all descendants; existing routes unchanged.\n    """\n    asked=set() if asked is None else asked','    """Nearest eligible external target, regardless of action type.\n    Tie: distance-adjusted combined defending strength, then tile ID.\n    Use reachable borders of the attacker and all descendants; existing routes unchanged.\n    """')
change('    diplomacy=[];war=[]','    pool=[]')
change('        ratio=strength_ratio(Ae,Be)\n        choice=(j,b,ad,bd,anchor,am,bm,A,B,Ae,Be)\n        if ratio>=submission_ratio:\n            if (a,hierarchy.root(b)) not in asked and (a,b) not in asked:\n                diplomacy.append(((Be,ad[a],int(j)),choice))\n        else:\n            war.append(((ad[a],Be,int(j)),choice))\n    pool=diplomacy or war','        choice=(j,b,ad,bd,anchor,am,bm,A,B,Ae,Be)\n        pool.append(((ad[a],Be,int(j)),choice))')
change(',repeat_submission=True):','):')
change('used=set();asked=set();wars=aw=dw=0;','used=set();wars=aw=dw=0;')
change('choice=select_target(owner,a,base,extra,hierarchy,submission_ratio,asked)','choice=select_target(owner,a,base,extra,hierarchy,submission_ratio)')
change('    # Each requester may ask the same sovereign only once per year.\n    if repeat_submission and ((a,target_root) in asked or (a,b) in asked):continue\n    if hierarchy.submit(target_root,a):\n     asked.update(((a,target_root),(a,b)))','    # A submission and a war use the same annual action right.\n    if hierarchy.submit(target_root,a):')
change('     if repeat_submission:used.remove(a)\n','')
(p/'civitas_unified_policy.py').write_text(s)
