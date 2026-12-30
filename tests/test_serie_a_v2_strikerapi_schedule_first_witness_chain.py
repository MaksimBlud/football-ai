import hashlib, json, unittest
import serie_a_v2_strikerapi_schedule_first_witness_chain as c
REPO="MaksimBlud/football-ai"; ISSUE=777; KICK="2026-12-30T20:00:00Z"
TARGET={"game_id":"g1","home_team_id":"h1","away_team_id":"a1","kickoff_utc":KICK}
def canon(v): return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def sha(v): return hashlib.sha256(v).hexdigest()
def w(cid,t,p): return {"comment_id":cid,"created_at_utc":t,"payload":p,"payload_sha256":sha(canon(p))}
class ScheduleFirstTests(unittest.TestCase):
 def setUp(self):
  common={"repository":REPO,"issue_number":ISSUE,"target_outcomes_read":False,"no_bet":True,"evaluation_eligible":False}
  self.sp={**common,"schema_version":c.SCHEDULE_SCHEMA,"kind":"SCHEDULE_RESPONSE","request_sha256":"1"*64,"response_sha256":"2"*64,"target_fixture":TARGET}; self.s=w(10,"2026-12-30T10:00:00Z",self.sp)
  self.sm={"source_archive_sha256":"4"*64,"schedule_witness_comment_id":10,"schedule_witness_payload_sha256":self.s["payload_sha256"],"target_fixture":TARGET,"target_outcomes_read":False,"no_bet":True,"evaluation_eligible":False}; self.smb=canon(self.sm)
  self.xp={**common,"schema_version":c.SOURCE_SCHEMA,"kind":"SOURCE_BUNDLE","bundle_manifest_sha256":sha(self.smb),**self.sm}; self.x=w(11,"2026-12-30T11:00:00Z",self.xp)
  self.qm={"source_archive_sha256":"4"*64,"schedule_witness_comment_id":10,"schedule_witness_payload_sha256":self.s["payload_sha256"],"source_witness_comment_id":11,"source_witness_payload_sha256":self.x["payload_sha256"],"target_fixture":TARGET,"target_outcomes_read":False,"no_bet":True,"evaluation_eligible":False}; self.qmb=canon(self.qm)
  self.qp={**common,"schema_version":c.QUOTE_SCHEMA,"kind":"QUOTE_BUNDLE","quote_bundle_manifest_sha256":sha(self.qmb),**self.qm}; self.q=w(12,"2026-12-30T12:00:00Z",self.qp)
  self.rows=[{"captured_at_utc":"2026-12-30T11:30:00Z"},{"captured_at_utc":"2026-12-30T11:45:00Z"}]
 def check(self,s=None,x=None,q=None,rows=None,smb=None,qmb=None,kick=KICK): return c.verify_schedule_first_chain(s or self.s,x or self.x,q or self.q,self.rows if rows is None else rows,source_manifest_bytes=self.smb if smb is None else smb,quote_manifest_bytes=self.qmb if qmb is None else qmb,kickoff_utc=kick)
 def test_valid_schedule_source_quote_order_and_closed_evaluation(self):
  r=self.check(); self.assertTrue(r["schedule_before_source_server_time_attested"]); self.assertTrue(r["source_before_quote_server_time_attested"]); self.assertFalse(r["quote_receipt_eligible_for_evaluation"]); self.assertFalse(r["target_outcomes_read"]); self.assertFalse(r["model_inference_performed"]); self.assertTrue(r["no_bet"])
 def test_source_must_reference_exact_schedule_id_and_sha(self):
  bad=w(11,"2026-12-30T11:00:00Z",{**self.xp,"schedule_witness_comment_id":99})
  badqm={**self.qm,"source_witness_payload_sha256":bad["payload_sha256"]}; badq=w(12,"2026-12-30T12:00:00Z",{**self.qp,"source_witness_payload_sha256":bad["payload_sha256"],"quote_bundle_manifest_sha256":sha(canon(badqm))})
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"exact schedule witness"): self.check(x=bad,q=badq,qmb=canon(badqm))
 def test_quote_must_reference_exact_source_id_and_sha(self):
  bad=w(12,"2026-12-30T12:00:00Z",{**self.qp,"source_witness_comment_id":99})
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"exact source witness"): self.check(q=bad)
 def test_source_and_quote_must_share_source_archive_sha(self):
  bad=w(12,"2026-12-30T12:00:00Z",{**self.qp,"source_archive_sha256":"9"*64})
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"different source archive"): self.check(q=bad)
 def test_server_order_must_be_strict(self):
  bad=w(11,"2026-12-30T09:59:59Z",self.xp)
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"schedule < source < quote"): self.check(x=bad)
 def test_quote_witness_must_follow_source(self):
  bad=w(12,"2026-12-30T10:59:59Z",self.qp)
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"schedule < source < quote"): self.check(q=bad)
 def test_quote_snapshot_must_follow_source(self):
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"outside source-witnessed"): self.check(rows=[{"captured_at_utc":"2026-12-30T10:59:59Z"}])
 def test_quote_snapshot_must_precede_kickoff(self):
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"outside source-witnessed"): self.check(rows=[{"captured_at_utc":KICK}])
 def test_target_identity_must_match(self):
  bad_target={**TARGET,"away_team_id":"other"}; bad_sm={**self.sm,"target_fixture":bad_target}; bad_smb=canon(bad_sm)
  badxp={**self.xp,"bundle_manifest_sha256":sha(bad_smb),"target_fixture":bad_target}; badx=w(11,"2026-12-30T11:00:00Z",badxp)
  bad_qm={**self.qm,"source_witness_payload_sha256":badx["payload_sha256"]}; bad_qmb=canon(bad_qm); bad_qp={**self.qp,"quote_bundle_manifest_sha256":sha(bad_qmb),"source_witness_payload_sha256":badx["payload_sha256"]}; badq=w(12,"2026-12-30T12:00:00Z",bad_qp)
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"source manifest bytes do not bind"): self.check(x=badx,q=badq,smb=bad_smb,qmb=bad_qmb)
 def test_requested_kickoff_must_match(self):
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"requested kickoff"): self.check(kick="2026-12-30T21:00:00Z")
 def test_payload_sha_tampering_is_rejected(self):
  bad=dict(self.x); bad["payload"]={**self.xp,"source_archive_sha256":"9"*64}
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"payload SHA mismatch"): self.check(x=bad)
 def test_extra_outcome_fields_are_rejected(self):
  bad=w(10,"2026-12-30T10:00:00Z",{**self.sp,"result":"H"})
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"fields differ"): self.check(s=bad)
 def test_different_issue_is_rejected(self):
  bad=w(11,"2026-12-30T11:00:00Z",{**self.xp,"issue_number":778})
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"different repositories or issues"): self.check(x=bad)
 def test_source_manifest_bytes_must_bind_schedule(self):
  bad=canon({**self.sm,"schedule_witness_comment_id":99}); badx=w(11,"2026-12-30T11:00:00Z",{**self.xp,"bundle_manifest_sha256":sha(bad)})
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"source manifest bytes do not bind"): self.check(x=badx,smb=bad)
 def test_quote_manifest_bytes_must_bind_source(self):
  bad=canon({**self.qm,"source_witness_comment_id":99}); badq=w(12,"2026-12-30T12:00:00Z",{**self.qp,"quote_bundle_manifest_sha256":sha(bad)})
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"quote manifest bytes do not bind"): self.check(q=badq,qmb=bad)
 def test_quote_rows_are_read_only_for_capture_time(self):
  r=self.check(rows=[{"captured_at_utc":"2026-12-30T11:30:00Z","home_odds":1.8,"result":"H"}]); self.assertTrue(r["source_before_quote_server_time_attested"]); self.assertFalse(r["target_outcomes_read"])
if __name__=="__main__": unittest.main()
