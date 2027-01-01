import unittest,tempfile
from pathlib import Path
from ml_registry import save,load
class RegistryTests(unittest.TestCase):
    def test_registry(self):
        with tempfile.TemporaryDirectory() as root:
            scope={"market":"ETH/USD","timeframe":"MN"}
            model={"weights":[1.],"mean":[0.],"scale":[1.],"bias":0.}
            key=save(root,scope,"a"*64,["rsi"],model,{"brier":.2})
            self.assertEqual(load(root,key,scope)["model"],model)
            with self.assertRaises(ValueError):load(root,key,{"market":"EUR/USD"})
            (Path(root)/(key+".json")).write_text("{}")
            with self.assertRaises(ValueError):load(root,key,scope)
