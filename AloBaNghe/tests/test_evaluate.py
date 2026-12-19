import csv
import tempfile
import unittest
from pathlib import Path
from tools.evaluate import (normalize,distance,asr_evaluate,speaker_evaluate,ASR_M,ASR_O,SPEAKER_M,SPEAKER_O)

class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
    def tearDown(self):
        self.tmp.cleanup()
    def put(self,name,columns,rows):
        p=self.root/name
        with p.open("w",encoding="utf-8",newline="") as f:
            w=csv.writer(f); w.writerow(columns); w.writerows(rows)
        return p
    def asr(self,rows,observations):
        return asr_evaluate(self.put("m.csv",ASR_M,rows),self.put("o.csv",ASR_O,observations))
    def speakers(self,rows,observations):
        return speaker_evaluate(self.put("m.csv",SPEAKER_M,rows),self.put("o.csv",SPEAKER_O,observations))
    def test_normalization_diacritics_and_negation(self):
        self.assertEqual(normalize("KHÔNG,  phải!"),"không phải")
        self.assertNotEqual(normalize("má"),normalize("ma"))
        self.assertEqual(normalize("ma\u0301"),"má")
        self.assertEqual(distance(["không","đi"],["đi"]),1)
    def test_micro_wer_failure_and_silence(self):
        r=self.asr([("a","heldout","S01","BAC","quiet","speech","không đi",1000),
                    ("b","heldout","S02","NAM","household","speech","đi chợ",2000),
                    ("c","heldout","S00","NA","silence","silence","",3600000)],
                   [("a","OK","đi","ENDPOINTED","","300","500"),
                    ("b","FAIL","","ENDPOINTED","","",""),
                    ("c","OK","xin chào","ENDPOINTED","","","")])
        a=r["aggregate"]
        self.assertEqual(a["wer_vi"],.75)
        self.assertEqual(a["speech_coverage"],.5)
        self.assertEqual(a["silence_false_text_clips_per_hour"],1)
        self.assertEqual(a["final_latency_ms"]["coverage"],.5)
        self.assertIsNone(a["first_partial_ms"])
        self.assertEqual(r["by_region"]["BAC"]["wer_vi"],.5)
    def test_streaming_p95_and_missing_timing(self):
        r=self.asr([("a","heldout","S01","BAC","quiet","speech","mẹ",1000),
                    ("b","heldout","S02","NAM","quiet","speech","bà",1000)],
                   [("a","OK","mẹ","STREAMING","100","300","50"),
                    ("b","OK","bà","STREAMING","","400","50")])["aggregate"]
        self.assertEqual(r["first_partial_ms"]["coverage"],.5)
        self.assertEqual(r["final_latency_ms"]["p95"],400)
        self.assertEqual(r["cer"],0)
    def test_reject_missing_and_duplicate(self):
        m=[("a","heldout","S01","BAC","quiet","speech","mẹ",1000)]
        o=("a","OK","mẹ","ENDPOINTED","","300","100")
        with self.assertRaisesRegex(ValueError,"coverage mismatch"):
            self.asr(m,[("b",*o[1:])])
        with self.assertRaisesRegex(ValueError,"duplicate"):
            self.asr(m,[o,o])
    def test_reject_invalid_timings_and_false_fail(self):
        m=[("a","heldout","S01","BAC","quiet","speech","mẹ",1000)]
        for o in [("a","OK","mẹ","ENDPOINTED","100","300","100"),
                  ("a","OK","mẹ","STREAMING","2000","300","100"),
                  ("a","OK","mẹ","STREAMING","nan","300","100"),
                  ("a","FAIL","mẹ","ENDPOINTED","","",""),
                  ("a","OK","","ENDPOINTED","","","")]:
            with self.subTest(o=o),self.assertRaises(ValueError):
                self.asr(m,[o])
    def test_speaker_false_shrink_unknown_and_missing(self):
        r=self.speakers([("1","OWNER"),("2","OTHER"),("3","OTHER"),("4","OTHER"),("5","UNKNOWN")],
                        [("1","OWNER","SMALL"),("2","OWNER","SMALL"),("3","OTHER","HIDDEN"),
                         ("4","UNKNOWN","MISSING"),("5","UNKNOWN","LARGE")])
        self.assertEqual(r["other_false_shrink_rate"],round(2/3,6))
        self.assertEqual(r["other_missing"],1)
        self.assertEqual(r["predicted_nonowner_shrink_policy_violations"],1)
        self.assertEqual(r["truth_unknown_shrink"],0)
        self.assertEqual(r["owner_precision"],.5)
    def test_speaker_zero_denominator(self):
        r=self.speakers([("1","OWNER")],[("1","UNKNOWN","LARGE")])
        self.assertIsNone(r["other_false_shrink_rate"])
        self.assertIsNone(r["owner_precision"])
        self.assertEqual(r["owner_recall"],0)
    def test_mixed_split_rejected(self):
        m=[("a","heldout","S01","BAC","quiet","speech","mẹ",1000),
           ("b","calibration","S02","NAM","quiet","speech","mẹ",1000)]
        with self.assertRaisesRegex(ValueError,"one valid split"):
            self.asr(m,[("a","OK","mẹ","ENDPOINTED","","300","100"),("b","OK","mẹ","ENDPOINTED","","300","100")])

if __name__=="__main__":
    unittest.main()
