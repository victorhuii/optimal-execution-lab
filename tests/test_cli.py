import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from executionlab.model import uniform_model


class CliTests(unittest.TestCase):
    def test_offline_complete_demo(self):
        with tempfile.TemporaryDirectory() as folder:
            result=subprocess.run([sys.executable,'-m','executionlab','demo','--output',folder],capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,0,result.stderr);report=json.loads((Path(folder)/'evaluation.json').read_text())
            self.assertTrue(report['hypothetical']);self.assertFalse(report['calibrated_to_market']);self.assertEqual(len(report['schedules']),7)
            self.assertTrue((Path(folder)/'RESULTS.md').is_file())
            for row in report['schedules']:
                if row['certificate']:self.assertTrue(row['certificate']['converged'])

    def test_custom_model_and_rejected_json(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);model=root/'model.json';model.write_text(json.dumps(uniform_model(intervals=8).data()));base=[sys.executable,'-m','executionlab','solve','--model',str(model),'--output',str(root/'out')]
            result=subprocess.run(base,capture_output=True,text=True);self.assertEqual(result.returncode,0,result.stderr)
            solution=json.loads((root/'out/solution.json').read_text());self.assertTrue(solution['certificate']['converged'])
            for bad in ['{"quantity":NaN}','{"quantity":1,"quantity":2}','{"unknown":1}']:
                model.write_text(bad);self.assertEqual(subprocess.run(base,capture_output=True).returncode,2)
