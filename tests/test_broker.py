import unittest
import json
from pathlib import Path
from broker import checked
class BrokerTests(unittest.TestCase):
    def setUp(self):
        self.cfg=json.loads(Path("broker.example.json").read_text())
        self.cfg.update(enabled=True,account="example",partition="example",remote_script="/approved/smoke.sbatch")
        self.req=json.loads(Path("examples/request.json").read_text())
    def test_valid(self):
        self.assertEqual(checked(self.cfg,self.req),self.req)
    def test_injection(self):
        for k,v in [("account","a;ls"),("remote_script","/a/../b"),("ssh_alias","-oProxyCommand=x")]:
            with self.assertRaises(ValueError): checked(dict(self.cfg,**{k:v}),self.req)
    def test_budget(self):
        with self.assertRaises(ValueError): checked(self.cfg,dict(self.req,gpus=99))
    def test_disabled(self):
        with self.assertRaises(ValueError): checked(dict(self.cfg,enabled=False),self.req)
