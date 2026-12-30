import hashlib, json, unittest
import serie_a_v2_strikerapi_schedule_first_witness_chain as c
REPO="MaksimBlud/football-ai"; ISSUE=777; KICK="2026-12-30T20:00:00Z"
TARGET={"game_id":"g1","home_team_id":"h1","away_team_id":"a1","kickoff_utc":KICK}
def canon(v): return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def sha(v): return hashlib.sha256(v).hexdigest()
def w(cid,t,p): return {"comment_id":cid,"created_at_utc":t,"payload":p,"payload_sha256":sha(canon(p))}
class ScheduleFirstTests(unittest.TestCase):
 def setUp(self):
  self.common={"repository":REPO,"issue_number":ISSUE,"target_outcomes_read":False,"no_bet":True,"evaluation_eligible":False}
  self.req=canon({"date":"2026-12-30","league":"seriea","limit":200,"offset":0,"season":2026,"stage":"league","status":"scheduled"})
  self.resp=canon({"data":{"games":[{"game_id":"g1","season":2026,"stage":"Regular Season","date":"2026-12-30","starts_at":KICK,"status":"scheduled","status_detail":"Wed, December 30","home":{"team_id":"h1","abbrev":"HOM","name":"Home FC","score":None},"away":{"team_id":"a1","abbrev":"AWY","name":"Away FC","score":None},"result":None,"neutral_site":None,"venue":"Stadium","city":"City","attendance":None,"updated_at":"2026-12-29T10:00:00Z","shot_coverage":None}],"count":1,"next_offset":None,"summary":{"scope":"every final match the filters match, not only this page","games":0,"goals_per_game":0.0,"over_1_5":0.0,"over_2_5":0.0,"over_3_5":0.0,"both_teams_scored":0.0,"home_win":0.0,"draw":0.0,"away_win":0.0}}})
  self.archive=b"source-archive"; self.qarchive=b"quote-archive"
  self.sp={**self.common,"schema_version":c.SCHEDULE_SCHEMA,"kind":"SCHEDULE_RESPONSE","request_sha256":sha(self.req),"response_sha256":sha(self.resp),"target_fixture":TARGET}; self.s=w(10,"2026-12-30T10:00:00Z",self.sp)
  self.sm={"source_archive_sha256":sha(self.archive),"schedule_witness_comment_id":10,"schedule_witness_payload_sha256":self.s["payload_sha256"],"target_fixture":TARGET,"target_outcomes_read":False,"no_bet":True,"evaluation_eligible":False}; self.smb=canon(self.sm)
  self.xp={**self.common,"schema_version":c.SOURCE_SCHEMA,"kind":"SOURCE_BUNDLE","bundle_manifest_sha256":sha(self.smb),**self.sm}; self.x=w(11,"2026-12-30T11:00:00Z",self.xp)
  self.rows=[{"target_fixture":TARGET,"captured_at_utc":"2026-12-30T11:30:00Z"},{"target_fixture":TARGET,"captured_at_utc":"2026-12-30T11:45:00Z"}]
  self.projection=[{"target_fixture":c._target(TARGET),"captured_at_utc":c._utc(r["captured_at_utc"],"test capture").isoformat()} for r in self.rows]
  self.qm={"source_archive_sha256":sha(self.archive),"quote_archive_sha256":sha(self.qarchive),"quote_snapshot_projection_sha256":sha(canon(self.projection)),"schedule_witness_comment_id":10,"schedule_witness_payload_sha256":self.s["payload_sha256"],"source_witness_comment_id":11,"source_witness_payload_sha256":self.x["payload_sha256"],"target_fixture":TARGET,"target_outcomes_read":False,"no_bet":True,"evaluation_eligible":False}; self.qmb=canon(self.qm)
  self.qp={**self.common,"schema_version":c.QUOTE_SCHEMA,"kind":"QUOTE_BUNDLE","quote_bundle_manifest_sha256":sha(self.qmb),**self.qm}; self.q=w(12,"2026-12-30T12:00:00Z",self.qp)
 def _rebind_chain(self):
  self.s=w(10,"2026-12-30T10:00:00Z",self.sp)
  self.sm.update({"source_archive_sha256":sha(self.archive),"schedule_witness_comment_id":self.s["comment_id"],"schedule_witness_payload_sha256":self.s["payload_sha256"]})
  self.smb=canon(self.sm)
  self.xp.update({"bundle_manifest_sha256":sha(self.smb),"source_archive_sha256":sha(self.archive),"schedule_witness_comment_id":self.s["comment_id"],"schedule_witness_payload_sha256":self.s["payload_sha256"]})
  self.x=w(11,"2026-12-30T11:00:00Z",self.xp)
  self.qm.update({"source_archive_sha256":sha(self.archive),"quote_archive_sha256":sha(self.qarchive),"schedule_witness_comment_id":self.s["comment_id"],"schedule_witness_payload_sha256":self.s["payload_sha256"],"source_witness_comment_id":self.x["comment_id"],"source_witness_payload_sha256":self.x["payload_sha256"]})
  self.qmb=canon(self.qm)
  self.qp={**self.common,"schema_version":c.QUOTE_SCHEMA,"kind":"QUOTE_BUNDLE","quote_bundle_manifest_sha256":sha(self.qmb),**self.qm}
  self.q=w(12,"2026-12-30T12:00:00Z",self.qp)

 def check(self,s=None,x=None,q=None,rows=None,req=None,resp=None,archive=None,qarchive=None,smb=None,qmb=None,kick=KICK): return c.verify_schedule_first_chain(s or self.s,x or self.x,q or self.q,self.rows if rows is None else rows,schedule_request_bytes=self.req if req is None else req,schedule_response_bytes=self.resp if resp is None else resp,source_archive_bytes=self.archive if archive is None else archive,source_manifest_bytes=self.smb if smb is None else smb,quote_archive_bytes=self.qarchive if qarchive is None else qarchive,quote_manifest_bytes=self.qmb if qmb is None else qmb,kickoff_utc=kick)
 def test_valid_schedule_source_quote_order_and_closed_evaluation(self):
  r=self.check(); self.assertTrue(r["schedule_before_source_server_time_attested"]); self.assertTrue(r["source_before_quote_server_time_attested"]); self.assertFalse(r["quote_receipt_eligible_for_evaluation"]); self.assertFalse(r["target_outcomes_read"]); self.assertFalse(r["model_inference_performed"]); self.assertTrue(r["no_bet"])
 def test_source_must_reference_exact_schedule_id_and_sha(self):
  bad=w(11,"2026-12-30T11:00:00Z",{**self.xp,"schedule_witness_comment_id":99}); badqm={**self.qm,"source_witness_payload_sha256":bad["payload_sha256"]}; badq=w(12,"2026-12-30T12:00:00Z",{**self.qp,"source_witness_payload_sha256":bad["payload_sha256"],"quote_bundle_manifest_sha256":sha(canon(badqm))})
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"exact schedule witness"): self.check(x=bad,q=badq,qmb=canon(badqm))
 def test_quote_must_reference_exact_source_id_and_sha(self):
  badqm={**self.qm,"source_witness_comment_id":99}; bad=w(12,"2026-12-30T12:00:00Z",{**self.qp,"source_witness_comment_id":99,"quote_bundle_manifest_sha256":sha(canon(badqm))})
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"quote manifest bytes do not bind"): self.check(q=bad,qmb=canon(badqm))
 def test_source_and_quote_must_share_source_archive_sha(self):
  badqm={**self.qm,"source_archive_sha256":"9"*64}; bad=w(12,"2026-12-30T12:00:00Z",{**self.qp,"source_archive_sha256":"9"*64,"quote_bundle_manifest_sha256":sha(canon(badqm))})
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"quote manifest bytes do not bind"): self.check(q=bad,qmb=canon(badqm))
 def test_server_order_must_be_strict(self):
  bad=w(11,"2026-12-30T09:59:59Z",self.xp)
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"schedule < source < quote"): self.check(x=bad)
 def test_quote_witness_must_follow_source(self):
  bad=w(12,"2026-12-30T10:59:59Z",self.qp)
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"schedule < source < quote"): self.check(q=bad)
 def test_quote_snapshot_must_follow_source(self):
  bad=[{"target_fixture":TARGET,"captured_at_utc":"2026-12-30T10:59:59Z"}]
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"outside source-witnessed"): self.check(rows=bad)
 def test_quote_snapshot_must_precede_kickoff(self):
  bad=[{"target_fixture":TARGET,"captured_at_utc":KICK}]
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"outside source-witnessed"): self.check(rows=bad)
 def test_quote_snapshot_must_match_target_fixture(self):
  bad=[{"target_fixture":{**TARGET,"away_team_id":"other"},"captured_at_utc":"2026-12-30T11:30:00Z"}]
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"target fixture differs"): self.check(rows=bad)
 def test_target_identity_must_match(self):
  bad_target={**TARGET,"away_team_id":"other"}; bad_sm={**self.sm,"target_fixture":bad_target}; bad_smb=canon(bad_sm); badxp={**self.xp,"bundle_manifest_sha256":sha(bad_smb),"target_fixture":bad_target}; badx=w(11,"2026-12-30T11:00:00Z",badxp)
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
 def test_schedule_request_bytes_sha_is_exact(self):
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"schedule request bytes SHA mismatch"): self.check(req=b"different")
 def test_schedule_response_bytes_sha_is_exact(self):
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"schedule response bytes SHA mismatch"): self.check(resp=b"different")
 def test_source_archive_bytes_sha_is_exact(self):
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"source archive bytes SHA mismatch"): self.check(archive=b"different")
 def test_quote_archive_bytes_sha_is_exact(self):
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"quote archive bytes SHA mismatch"): self.check(qarchive=b"different")
 def test_quote_projection_sha_is_exact(self):
  badqm={**self.qm,"quote_snapshot_projection_sha256":"9"*64}; bad=w(12,"2026-12-30T12:00:00Z",{**self.qp,"quote_snapshot_projection_sha256":"9"*64,"quote_bundle_manifest_sha256":sha(canon(badqm))})
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"quote snapshot projection SHA mismatch"): self.check(q=bad,qmb=canon(badqm))
 def test_witness_comment_ids_must_be_distinct(self):
  cases = (
   ("schedule-source", {"x": {**self.x, "comment_id": self.s["comment_id"]}}),
   ("schedule-quote", {"q": {**self.q, "comment_id": self.s["comment_id"]}}),
   ("source-quote", {"q": {**self.q, "comment_id": self.x["comment_id"]}}),
  )
  for label, kwargs in cases:
   with self.subTest(pair=label):
    with self.assertRaisesRegex(c.ScheduleFirstWitnessError, "must have distinct GitHub comment IDs"):
     self.check(**kwargs)

 def test_quote_snapshot_projection_rejects_unbound_market_or_outcome_fields(self):
  for field, value in (("home_odds", 1.8), ("result", "H")):
   rows = [{**self.rows[0], field: value}, self.rows[1]]
   with self.subTest(field=field):
    with self.assertRaisesRegex(c.ScheduleFirstWitnessError, "only target_fixture and captured_at_utc"):
     self.check(rows=rows)

 def test_empty_schedule_request_bytes_are_rejected_even_when_sha_matches(self):
  self.req=b""
  self.sp["request_sha256"]=sha(self.req)
  self._rebind_chain()
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"schedule request exact non-empty bytes are required"): self.check()

 def test_empty_schedule_response_bytes_are_rejected_even_when_sha_matches(self):
  self.resp=b""
  self.sp["response_sha256"]=sha(self.resp)
  self._rebind_chain()
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"schedule response exact non-empty bytes are required"): self.check()

 def test_empty_source_archive_bytes_are_rejected_even_when_sha_matches(self):
  self.archive=b""
  self._rebind_chain()
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"source archive exact non-empty bytes are required"): self.check()

 def test_empty_quote_archive_bytes_are_rejected_even_when_sha_matches(self):
  self.qarchive=b""
  self._rebind_chain()
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"quote archive exact non-empty bytes are required"): self.check()

 def test_schedule_response_market_fields_are_rejected_even_with_matching_sha(self):
  envelope=json.loads(self.resp); envelope["data"]["games"][0]["win_prob"]={"home":0.5,"draw":0.2,"away":0.3}
  self.resp=canon(envelope); self.sp["response_sha256"]=sha(self.resp); self._rebind_chain()
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"outcome-blind list_games fixture projection"): self.check()

 def test_schedule_response_nonzero_completed_match_summary_is_rejected(self):
  envelope=json.loads(self.resp); envelope["data"]["summary"]["games"]=1; envelope["data"]["summary"]["home_win"]=1.0
  self.resp=canon(envelope); self.sp["response_sha256"]=sha(self.resp); self._rebind_chain()
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"outcome-blind list_games fixture projection"): self.check()

 def test_schedule_response_non_null_result_is_rejected(self):
  envelope=json.loads(self.resp); envelope["data"]["games"][0]["result"]="H"
  self.resp=canon(envelope); self.sp["response_sha256"]=sha(self.resp); self._rebind_chain()
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"outcome-blind list_games fixture projection"): self.check()

 def test_schedule_response_non_null_score_is_rejected(self):
  envelope=json.loads(self.resp); envelope["data"]["games"][0]["home"]["score"]=1
  self.resp=canon(envelope); self.sp["response_sha256"]=sha(self.resp); self._rebind_chain()
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"outcome-blind list_games fixture projection"): self.check()

 def test_schedule_request_must_use_exact_target_utc_date(self):
  request=json.loads(self.req); request["date"]="2026-12-29"
  self.req=canon(request); self.sp["request_sha256"]=sha(self.req); self._rebind_chain()
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"date differs"): self.check()

 def test_schedule_request_rejects_get_schedule_or_market_contract(self):
  self.req=canon({"days":7,"league":"seriea"})
  self.sp["request_sha256"]=sha(self.req); self._rebind_chain()
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"request fields differ"): self.check()

 def test_schedule_request_team_filter_must_match_target(self):
  request=json.loads(self.req); request["team"]="other-team"
  self.req=canon(request); self.sp["request_sha256"]=sha(self.req); self._rebind_chain()
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"team filter differs"): self.check()

 def test_schedule_response_target_identity_must_match_witness(self):
  envelope=json.loads(self.resp); envelope["data"]["games"][0]["away"]["team_id"]="other-team"
  self.resp=canon(envelope); self.sp["response_sha256"]=sha(self.resp); self._rebind_chain()
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"schedule response target fixture differs"): self.check()

 def test_schedule_response_target_must_be_present_exactly_once(self):
  envelope=json.loads(self.resp); envelope["data"]["games"]=[]
  envelope["data"]["count"]=0
  self.resp=canon(envelope); self.sp["response_sha256"]=sha(self.resp); self._rebind_chain()
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"no scheduled fixtures"): self.check()


 def _github_comment(self, witness, witness_kind, *, author="MaksimBlud", issue_url=None, updated_at=None, body=None):
  marker=c.WITNESS_COMMENT_MARKERS[witness_kind]
  created=witness["created_at_utc"]
  payload_body=marker+"\n"+canon(witness["payload"]).decode("utf-8")
  return {
   "id":witness["comment_id"],
   "created_at":created,
   "updated_at":created if updated_at is None else updated_at,
   "issue_url":f"https://api.github.com/repos/{REPO}/issues/{ISSUE}" if issue_url is None else issue_url,
   "user":{"login":author},
   "body":payload_body if body is None else body,
  }

 def test_owner_authenticated_comment_chain_passes_without_network_access(self):
  result=c.verify_schedule_first_chain_from_comments(
   self._github_comment(self.s,"schedule"),
   self._github_comment(self.x,"source"),
   self._github_comment(self.q,"quote"),
   self.rows,
   repository=REPO,
   issue_number=ISSUE,
   expected_author="MaksimBlud",
   schedule_request_bytes=self.req,
   schedule_response_bytes=self.resp,
   source_archive_bytes=self.archive,
   source_manifest_bytes=self.smb,
   quote_archive_bytes=self.qarchive,
   quote_manifest_bytes=self.qmb,
   kickoff_utc=KICK,
  )
  self.assertTrue(result["schedule_before_source_server_time_attested"])
  self.assertTrue(result["source_before_quote_server_time_attested"])
  self.assertFalse(result["quote_receipt_eligible_for_evaluation"])

 def test_witness_comment_from_non_owner_is_rejected(self):
  comment=self._github_comment(self.s,"schedule",author="not-owner")
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"author is not the repository owner"):
   c.verify_schedule_first_witness_comment(comment,repository=REPO,issue_number=ISSUE,expected_author="MaksimBlud",witness_kind="schedule")

 def test_expected_author_must_be_repository_owner(self):
  comment=self._github_comment(self.s,"schedule")
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"expected author must be the repository owner"):
   c.verify_schedule_first_witness_comment(comment,repository=REPO,issue_number=ISSUE,expected_author="other-owner",witness_kind="schedule")

 def test_witness_comment_from_another_issue_is_rejected(self):
  comment=self._github_comment(self.s,"schedule",issue_url="https://api.github.com/repos/MaksimBlud/football-ai/issues/778")
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"another issue"):
   c.verify_schedule_first_witness_comment(comment,repository=REPO,issue_number=ISSUE,expected_author="MaksimBlud",witness_kind="schedule")

 def test_edited_witness_comment_is_rejected(self):
  comment=self._github_comment(self.s,"schedule",updated_at="2026-12-30T10:01:00Z")
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"was edited"):
   c.verify_schedule_first_witness_comment(comment,repository=REPO,issue_number=ISSUE,expected_author="MaksimBlud",witness_kind="schedule")

 def test_witness_comment_marker_is_required(self):
  comment=self._github_comment(self.s,"schedule",body="unmarked")
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"marker is missing"):
   c.verify_schedule_first_witness_comment(comment,repository=REPO,issue_number=ISSUE,expected_author="MaksimBlud",witness_kind="schedule")

 def test_witness_comment_json_must_be_canonical(self):
  marker=c.WITNESS_COMMENT_MARKERS["schedule"]
  body=marker+"\n"+json.dumps(self.sp,sort_keys=True,indent=2)
  comment=self._github_comment(self.s,"schedule",body=body)
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"not canonical JSON"):
   c.verify_schedule_first_witness_comment(comment,repository=REPO,issue_number=ISSUE,expected_author="MaksimBlud",witness_kind="schedule")

 def test_witness_comment_duplicate_json_keys_are_rejected(self):
  marker=c.WITNESS_COMMENT_MARKERS["schedule"]
  body=marker+'\n{"kind":"SCHEDULE_RESPONSE","kind":"SCHEDULE_RESPONSE"}'
  comment=self._github_comment(self.s,"schedule",body=body)
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"duplicate JSON key"):
   c.verify_schedule_first_witness_comment(comment,repository=REPO,issue_number=ISSUE,expected_author="MaksimBlud",witness_kind="schedule")

 def test_witness_comment_extra_payload_fields_are_rejected(self):
  marker=c.WITNESS_COMMENT_MARKERS["schedule"]
  payload={**self.sp,"result":"H"}
  body=marker+"\n"+canon(payload).decode("utf-8")
  comment=self._github_comment(self.s,"schedule",body=body)
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"payload fields differ"):
   c.verify_schedule_first_witness_comment(comment,repository=REPO,issue_number=ISSUE,expected_author="MaksimBlud",witness_kind="schedule")

 def test_witness_comment_target_outcome_flag_must_remain_false(self):
  marker=c.WITNESS_COMMENT_MARKERS["schedule"]
  payload={**self.sp,"target_outcomes_read":True}
  body=marker+"\n"+canon(payload).decode("utf-8")
  comment=self._github_comment(self.s,"schedule",body=body)
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"not outcome-blind"):
   c.verify_schedule_first_witness_comment(comment,repository=REPO,issue_number=ISSUE,expected_author="MaksimBlud",witness_kind="schedule")

 def test_witness_comment_requires_aware_server_timestamp(self):
  comment=self._github_comment(self.s,"schedule")
  comment["created_at"]="2026-12-30T10:00:00"
  comment["updated_at"]=comment["created_at"]
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"lacks timezone"):
   c.verify_schedule_first_witness_comment(comment,repository=REPO,issue_number=ISSUE,expected_author="MaksimBlud",witness_kind="schedule")

 def test_witness_comment_id_must_be_positive_integer(self):
  comment=self._github_comment(self.s,"schedule")
  comment["id"]=True
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"comment ID is invalid"):
   c.verify_schedule_first_witness_comment(comment,repository=REPO,issue_number=ISSUE,expected_author="MaksimBlud",witness_kind="schedule")

 def test_witness_comment_payload_schema_is_bound_to_witness_kind(self):
  body=c.WITNESS_COMMENT_MARKERS["source"]+"\n"+canon(self.sp).decode("utf-8")
  comment=self._github_comment(self.s,"schedule",body=body)
  with self.assertRaisesRegex(c.ScheduleFirstWitnessError,"schema/kind mismatch"):
   c.verify_schedule_first_witness_comment(comment,repository=REPO,issue_number=ISSUE,expected_author="MaksimBlud",witness_kind="source")

if __name__=="__main__": unittest.main()
