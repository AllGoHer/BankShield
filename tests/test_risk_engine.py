import importlib.util, sys, types
kafka=types.ModuleType("kafka"); kafka.KafkaConsumer=object; kafka.KafkaProducer=object; sys.modules.setdefault("kafka",kafka)
spec=importlib.util.spec_from_file_location("risk_app","risk_engine/app.py"); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
def base(): return {"signal_id":"s-1","customer_id":"c-1","account_id":"a-1","channel":"CARD"}
def test_no_signal_approves():
 d=mod.score_signal(base()); assert d["risk_score"]==0 and d["decision"]=="APPROVE"
def test_velocity_high_amount_review():
 s=base(); s.update(signal_velocity=True,signal_high_amount=True); d=mod.score_signal(s); assert d["risk_score"]==55 and d["decision"]=="REVIEW" and len(d["triggered_rules"])==2
def test_multiple_signals_capped():
 s=base(); s.update(signal_velocity=True,signal_high_amount=True,signal_declines=True,signal_account_takeover=True); d=mod.score_signal(s); assert d["risk_score"]==100 and d["decision"]=="BLOCK"
def test_ground_truth_is_not_used():
 s=base(); s["ground_truth_is_fraud"]=1; d=mod.score_signal(s); assert d["risk_score"]==0
