#!/usr/bin/env python3
import json, sys, time, random
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'engine'))
from domains import LOGIC_CIRC_DOMAIN
from v13_rsi_engine import (discover_algebraic_laws, mine_improved_library, evolve_meta_evaluator,
    synthesize_task, MetaEvaluator, hand_algebraic_knowledge, hand_macro_library)

SEEDS=[131,132,133,134,135]
OP_BUDGET=3000
POOL_LIMIT=8

def eval_arm(dom, arm, seed, tasks, alg, lib, evaluator, use_oe, use_inverses, raw_fh):
    rows=[]
    for t in tasks:
        r=synthesize_task(dom,t,op_budget=OP_BUDGET,alg=alg,lib=lib,evaluator=evaluator,use_oe=use_oe,use_inverses=use_inverses)
        rec={'seed':seed,'arm':arm,'task_id':r.task_id,'family':r.family,'status':r.status,'train_ok':r.train_ok,'hidden_ok':r.hidden_ok,
             'search_ops':r.search_ops,'pool_size':r.pool_size,'program':r.program_str}
        rows.append(rec); raw_fh.write(json.dumps(rec)+'\n')
    n=len(rows); solved=sum(1 for r in rows if r['status']==1); wrong=sum(1 for r in rows if r['status']==-1)
    return {'seed':seed,'arm':arm,'n':n,'solved':solved,'wrong':wrong,'solve_rate':solved/n,'wrong_rate':wrong/n,
            'mean_pool':sum(r['pool_size'] for r in rows)/n,'ops':sum(r['search_ops'] for r in rows)}

def main():
    dom=LOGIC_CIRC_DOMAIN
    raw_path=ROOT/'raw'/'pilot_rows.jsonl'; raw_path.parent.mkdir(parents=True,exist_ok=True)
    summaries=[]
    with raw_path.open('w') as raw_fh:
        for seed in SEEDS:
            t0=time.time()
            learn,test_proc=dom.generate_procedural(seed=seed,n_per_fam=2)
            test=test_proc+dom.hand_authored_tasks()
            alg=discover_algebraic_laws(dom)
            lib_g1,r1=mine_improved_library(dom,learn,OP_BUDGET,alg,evaluator=None,prefix='m_r1',max_unary=3,max_binary=2,use_inverses=True)
            # V13-style baseline: first-fit, OE on (but our engine fix changes OE target handling globally; so emulate old by using first-fit and pool_limit=1? no.)
            # Instead compare: (A) NO_META_EVAL first-fit with pool_limit=1 (old effective behavior) vs (B) TARGET_POOL_META evolved with pool_limit=8
            s_first = eval_arm(dom,'FIRST_FIT_POOL1',seed,test,alg,lib_g1,MetaEvaluator(mode='first_fit',pool_limit=1,adaptive_pool=False),True,True,raw_fh)
            # (C) target pool but first fit among pool (shows pool collection effect)
            s_pool_ff = eval_arm(dom,'TARGET_POOL_FIRSTFIT',seed,test,alg,lib_g1,MetaEvaluator(mode='first_fit',pool_limit=POOL_LIMIT,adaptive_pool=False),True,True,raw_fh)
            # (D) evolved meta-evaluator on target pools
            ev=evolve_meta_evaluator(dom,learn,OP_BUDGET,alg,lib_g1,pool_limit=POOL_LIMIT,seed=seed)
            s_meta = eval_arm(dom,'TARGET_POOL_META',seed,test,alg,lib_g1,ev,True,True,raw_fh)
            # (E) human MDL on same pools
            s_hand = eval_arm(dom,'HAND_MDL_POOL',seed,test,alg,lib_g1,MetaEvaluator(mode='hand_mdl',pool_limit=POOL_LIMIT,adaptive_pool=False),True,True,raw_fh)
            # (F) G0 plain
            s_g0 = eval_arm(dom,'G0_PLAIN',seed,test,None,None,None,False,False,raw_fh)
            for s in (s_g0,s_first,s_pool_ff,s_hand,s_meta): summaries.append(s)
            dt=time.time()-t0
            print(f"seed {seed} {dt:.1f}s | G0={s_g0['solve_rate']:.3f} wrong={s_g0['wrong_rate']:.3f} | FF1={s_first['solve_rate']:.3f} wrong={s_first['wrong_rate']:.3f} | poolFF={s_pool_ff['solve_rate']:.3f} wrong={s_pool_ff['wrong_rate']:.3f} meanPool={s_pool_ff['mean_pool']:.2f} | hand={s_hand['solve_rate']:.3f} wrong={s_hand['wrong_rate']:.3f} | meta={s_meta['solve_rate']:.3f} wrong={s_meta['wrong_rate']:.3f} pools={ev.provenance.get('informative_learn_pools')} w={ev.weights}", flush=True)
    # aggregate
    arms={}
    for s in summaries:
        a=arms.setdefault(s['arm'],{'n':0,'solved':0,'wrong':0,'ops':0,'mean_pool_sum':0.0,'seeds':0})
        a['n']+=s['n']; a['solved']+=s['solved']; a['wrong']+=s['wrong']; a['ops']+=s['ops']; a['mean_pool_sum']+=s['mean_pool']; a['seeds']+=1
    out={}
    for k,v in arms.items():
        out[k]={'solve_rate':v['solved']/v['n'],'wrong_rate':v['wrong']/v['n'],'n':v['n'],'ops':v['ops'],'mean_pool':v['mean_pool_sum']/v['seeds']}
    (ROOT/'raw'/'pilot_summary.json').write_text(json.dumps({'seeds':SEEDS,'op_budget':OP_BUDGET,'arms':out,'per_seed':summaries},indent=2))
    print('SUMMARY '+json.dumps(out))

if __name__=='__main__':
    main()
