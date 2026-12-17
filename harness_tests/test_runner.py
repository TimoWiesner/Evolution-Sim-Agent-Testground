import unittest, tempfile, json, pathlib, sys
from harness.core import specs, initial_state, ready, handoff_valid, adapter, usage, config, resolve_profile, choose_ready
from harness import core
class RunnerTests(unittest.TestCase):
 def test_task_graph(self):
  sp=specs();self.assertEqual(len(sp),29)
  self.assertEqual(len(set(sp)),29)
  for t,x in sp.items():
   for d in x['dependencies']:
    self.assertIn(d,sp);self.assertLess(int(d[-3:]),int(t[-3:]))
 def test_ready_deps(self):
  st=initial_state();self.assertEqual(ready(st),['TASK-001'])
  st['tasks']['TASK-001']['status']='DONE'
  self.assertIn('TASK-002',ready(st))
 def test_choice_is_deterministic(self):
  st=initial_state()
  for t in ('TASK-001','TASK-002'):st['tasks'][t]['status']='DONE'
  self.assertEqual(choose_ready(st),'TASK-003')
  st['tasks']['TASK-004']['status']='ACTIVE'
  self.assertEqual(choose_ready(st),'TASK-004')
 def test_handoff(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'x.json';p.write_text(json.dumps({'task_id':'TASK-001','phase':'review','cycle':1,'summary':'ok','changed_files':[],'decisions':[],'tests':[],'risks':[],'next_steps':[],'verdict':'FAIL','gaps':['missing']}))
   self.assertTrue(handoff_valid(p,'TASK-001','review',1)[0]);self.assertFalse(handoff_valid(p,'TASK-001','review',2)[0])
   d=json.loads(p.read_text());d.update(phase='implement',verdict='N/A');p.write_text(json.dumps(d))
   self.assertIn('complete',handoff_valid(p,'TASK-001','implement',1)[1])
   for bad in ('yes',None):
    d['complete']=bad;p.write_text(json.dumps(d));self.assertFalse(handoff_valid(p,'TASK-001','implement',1)[0])
   d['complete']=False;p.write_text(json.dumps(d));self.assertTrue(handoff_valid(p,'TASK-001','implement',1)[0])
 def test_prompt_names_complete_and_continuation(self):
  p=core.prompt_for('TASK-001','implement',2,'/tmp',seconds=1200,part=2)
  self.assertIn('complete: true only when',p);self.assertIn('CONTINUATION 2:',p);self.assertIn('/tmp/tasks/TASK-001/handoffs/implement-cycle2.part2.json',p)
  self.assertIn('after 20 minutes',p)
  self.assertIn('If tests written earlier are red, first make them pass by changing the product',p)
  for phase in ('plan','review'):self.assertNotIn('complete: true',core.prompt_for('TASK-001',phase,1,'/tmp'))
  self.assertNotIn('CONTINUATION',core.prompt_for('TASK-001','implement',1,'/tmp'))
 def test_runs_without_complete_field_have_unknown_counts(self):
  self.assertIsNone(core.implement_counts([{'phase':'implement'},{'phase':'plan'}])['implement_calls'])
  self.assertEqual(core.fmt_left({'implement_calls':None}),'—')
  c=core.implement_counts([{'phase':'implement','complete':False,'continuation':0},{'phase':'implement','complete':True,'continuation':1}])
  self.assertEqual(c,{'implement_calls':2,'implement_incomplete':1,'implement_continuations':1})
 def test_every_profile_has_an_adapter(self):
  cfg=config()
  for name in cfg['profiles']:
   p=resolve_profile(cfg,name);argv=adapter(p)
   self.assertEqual(argv[0],p['executable'])
   if p['model']:self.assertEqual(argv[argv.index('--model')+1],p['model'])
 def test_unknown_profile(self):
  with self.assertRaises(RuntimeError):resolve_profile(config(),'nope')
 def test_usage_unavailable(self):
  self.assertEqual(usage('opencode','blah')['cost_usd'],None)
 def test_usage_sums_and_reports_model(self):
  turn=json.dumps({'type':'turn.completed','usage':{'input_tokens':2,'output_tokens':3}})
  self.assertEqual(usage('codex',turn+'\n'+turn)['tokens'],10)
  u=usage('codex',json.dumps({'type':'turn.completed','usage':{'input_tokens':100,'cached_input_tokens':80,'output_tokens':7}}))
  self.assertEqual((u['input_tokens'],u['cached_input_tokens'],u['output_tokens'],u['tokens']),(20,80,7,107))
  out='\n'.join(json.dumps(x) for x in ({'type':'system','subtype':'init','model':'m-1'},{'type':'result','total_cost_usd':0.5,'usage':{'input_tokens':4,'output_tokens':6}}))
  self.assertEqual(usage('claude',out),{'tokens':10,'input_tokens':4,'cached_input_tokens':0,'output_tokens':6,'cost_usd':0.5,'reported_model':'m-1','subagents':0,'delegated':False,'estimated':False})
 def test_claude_results_are_session_totals(self):
  res=lambda out,cost:{'type':'result','session_id':'s','total_cost_usd':cost,'modelUsage':{'m':{'inputTokens':1,'cacheReadInputTokens':10,'outputTokens':out}}}
  u=usage('claude','\n'.join(json.dumps(x) for x in (res(5,0.1),res(8,0.3))))
  self.assertEqual((u['tokens'],u['cost_usd'],u['estimated']),(19,0.3,False))   # the last result, not the sum
  msg=lambda i,out:{'type':'assistant','message':{'id':i,'usage':{'input_tokens':2,'cache_read_input_tokens':100,'output_tokens':out}}}
  u=usage('claude','\n'.join(json.dumps(x) for x in (msg('a',3),msg('a',3),msg('b',4))))   # cut off: no result
  self.assertEqual((u['input_tokens'],u['cached_input_tokens'],u['output_tokens'],u['cost_usd'],u['estimated']),(4,200,7,None,True))
 def test_container_commands(self):
  from harness import core
  cfg=config();cfg['runs_root']='/tmp/evo-test-runs'
  run=core.Run('local-qwen',cfg=cfg,container=True)
  run.profile['executable']=sys.executable
  create=core.container_create_argv(run)
  self.assertEqual(create[create.index('--network')+1],'pasta:--map-guest-addr,none,-T,8080')
  self.assertIn(f'{run.workspace}:/workspace',create)
  self.assertIn(f'{run.home}:/root',create)
  self.assertTrue(any(x.endswith(':ro') for x in create))
  self.assertFalse(any(str(core.ROOT) in x for x in create))
  argv=core.phase_argv(run,'TASK-001','plan',1)
  self.assertEqual(argv[:2],['podman','exec'])
  self.assertEqual(argv[argv.index('timeout')+3],'7200')
  self.assertIn('--auto',argv)
  self.assertIn('WORKSPACE ROOT (absolute): /workspace',argv[-1])
  self.assertIn('/workspace/tasks/TASK-001/handoffs/plan-cycle1.json',argv[-1])
  self.assertNotIn(str(run.workspace),argv[-1])
 def test_host_mode_has_no_container_wrapper(self):
  from harness import core
  cfg=config();cfg['runs_root']='/tmp/evo-test-runs'
  run=core.Run('gpt-luna',cfg=cfg)
  argv=core.phase_argv(run,'TASK-001','plan',1)
  self.assertEqual(argv[0],'codex');self.assertIn('workspace-write',argv)
 def test_contract_is_protected_and_referenced(self):
  from harness import core
  self.assertIn('docs/CONTRACT.md',core.protected_manifest())
  self.assertIn('docs/CONTRACT.md',core.prompt_for('TASK-001','plan',1,'/tmp'))
  sp=specs()
  for t in ('TASK-002','TASK-003','TASK-019','TASK-021','TASK-022','TASK-023','TASK-028'):
   self.assertTrue(any('docs/CONTRACT.md' in c for c in sp[t]['acceptance_criteria']),t)
  contract=(core.ROOT/'starter/docs/CONTRACT.md').read_text()
  self.assertIn('--screenshots DIR',contract)
  # Version 2: movement and placement are part of the contract and owned by tasks.
  for word in ('--snapshot FILE','max_step','Animals move','spread over the whole world','motion.gif'):self.assertIn(word,contract)
  self.assertTrue(any('--snapshot' in c for c in sp['TASK-019']['acceptance_criteria']))
  self.assertTrue(any('change cell' in c for c in sp['TASK-013']['acceptance_criteria']))
  self.assertTrue(any('4×4' in c for c in sp['TASK-018']['acceptance_criteria']))
  self.assertEqual(sp['TASK-029']['dependencies'],['TASK-028'])
 def test_long_tasks_get_more_time(self):
  from harness import core
  long={t for t,s in specs().items() if s.get('timeout_factor')}
  self.assertEqual(long,{'TASK-018','TASK-019','TASK-021','TASK-022','TASK-024','TASK-025','TASK-026','TASK-027','TASK-028','TASK-029'})
  class R:profile={'phase_timeout_seconds':1800}
  self.assertEqual((core.phase_timeout(R,'TASK-001'),core.phase_timeout(R,'TASK-027')),(1800,3600))
  self.assertIn('after 60 minutes',core.prompt_for('TASK-027','plan',1,'/tmp',seconds=3600))
  self.assertNotIn('TIME LIMIT',core.prompt_for('TASK-001','plan',1,'/tmp'))
 def test_tasks_share_one_format(self):
  from harness import core
  sp=specs();self.assertEqual(len(sp),29)
  for t,s in sp.items():
   md=(core.ROOT/'tasks'/t/'task.md').read_text()
   for head in ('## Depends on','## Goal','## Must have','## Your decisions','## Not part of this task'):self.assertIn(head,md,t)
   self.assertIn(s['objective'],md)
   self.assertGreaterEqual(len(s['acceptance_criteria']),5,t)
   for c in s['acceptance_criteria']+s['decisions']+s['out_of_scope']:self.assertIn(c,md,t)
   ui=t in ('TASK-023','TASK-024','TASK-025','TASK-029')
   self.assertEqual('design_freedom' in s,ui,t);self.assertEqual('## Design freedom' in md,ui,t)
   if ui:
    self.assertIn('--screenshots',s['screenshots'])
    for c in s['design_freedom']:self.assertIn(c,md)
   eco=t in ('TASK-011','TASK-012','TASK-014','TASK-015','TASK-016')
   self.assertEqual('ecology_ideas' in s,eco,t);self.assertEqual('## Ecology ideas' in md,eco,t)
   for c in s.get('ecology_ideas',[]):self.assertIn(c,md,t)
   self.assertNotIn('Python versus Rust',md)
 def test_evaluation_keeps_tests_away_from_the_network(self):
  from harness import core
  cfg=config()
  prep,test=core.evaluation_commands(cfg,'n','img','/p','/o','/secret-eval',['TASK-002','TASK-001'])
  self.assertFalse(any('secret-eval' in x for x in prep))
  self.assertEqual(prep[prep.index('--network')+1],'pasta:--map-guest-addr,none')
  self.assertEqual(test[test.index('--network')+1],'none')
  self.assertIn('/secret-eval:/eval:ro',test)
  self.assertEqual(test[test.index('--done')+1],'TASK-001,TASK-002')
 def test_subagent_use_is_read_from_each_cli(self):
  out=json.dumps({'type':'result','total_cost_usd':0.1,'usage':{'input_tokens':4,'output_tokens':248},
   'modelUsage':{'m':{'inputTokens':6,'cacheCreationInputTokens':10,'cacheReadInputTokens':30,'outputTokens':297}},'subagent_stats':{'spawned':2}})
  u=usage('claude',out)
  self.assertEqual((u['input_tokens'],u['cached_input_tokens'],u['output_tokens'],u['subagents'],u['delegated']),(16,30,297,2,True))
  turn=json.dumps({'type':'turn.completed','usage':{'input_tokens':2,'output_tokens':3}})
  u=usage('codex',turn);self.assertEqual((u['subagents'],u['delegated']),(None,False))
  u=usage('codex',json.dumps({'type':'item.completed','item':{'type':'collab_tool_call','tool':'wait'}})+'\n'+turn)
  self.assertEqual((u['subagents'],u['delegated']),(None,True))
  part=lambda i:json.dumps({'type':'tool','part':{'type':'tool','tool':'task','callID':i}})
  u=usage('opencode',part('a')+'\n'+part('a')+'\n'+part('b'));self.assertEqual((u['subagents'],u['delegated']),(2,True))
 def test_subagent_track_changes_only_prompt_and_codex_session(self):
  from harness import core
  cfg=config();cfg['runs_root']='/tmp/evo-test-runs'
  for name in ('gpt-luna','claude-haiku'):
   a=core.Run(name,cfg=cfg);b=core.Run(name,'subagents',cfg=cfg)
   for r in (a,b):r.profile['executable']=sys.executable
   x=core.phase_argv(a,'TASK-001','plan',1);y=core.phase_argv(b,'TASK-001','plan',1)
   self.assertNotIn('DELEGATION:',x[-1]);self.assertIn('DELEGATION:',y[-1])
   self.assertEqual(x[-1],y[-1].replace(core.DELEGATION_NOTE,'').replace('/subagents/','/sequential/'))
   self.assertEqual([v for v in x[:-1] if v!='--ephemeral'],y[:-1])
   self.assertEqual('--ephemeral' in x,name=='gpt-luna');self.assertNotIn('--ephemeral',y)
if __name__=='__main__':unittest.main()
