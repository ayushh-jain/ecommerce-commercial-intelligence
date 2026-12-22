import unittest
from pathlib import Path
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parent
class TestCommerce(unittest.TestCase):
 def setUp(self): self.d=pd.read_csv(ROOT/"country_month.csv")
 def test_grain(self): self.assertFalse(self.d.duplicated(["month","country"]).any())
 def test_reconcile(self): self.assertTrue(np.allclose(self.d.net_gbp,self.d.gross_gbp-self.d.returns_gbp,atol=.001))
 def test_invoice_values(self):
  x=self.d[self.d.sales_orders>0]; self.assertTrue(np.allclose(x.aov_gbp,x.gross_gbp/x.sales_orders,atol=.001))
 def test_segments(self):
  s=pd.read_csv(ROOT/"customer_segments.csv"); import json
  self.assertEqual(s.customers.sum(),json.loads((ROOT/"source_manifest.json").read_text())["known_purchasing_customers"])
if __name__=="__main__":unittest.main()
