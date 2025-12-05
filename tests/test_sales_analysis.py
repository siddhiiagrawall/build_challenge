# tests/test_sales_analysis.py
import unittest
import tempfile
import os
from sales_analysis import read_sales_csv, total_count_and_amount, aggregate_by_quarter, aggregate_by_product

SAMPLE_CSV = """date,amount,product,customer,region
2023-01-01 00:00:00,10.00,P1,C1,NA
2023-02-15 12:00:00,20.00,P2,C2,NA
2023-04-01 00:00:00,5.50,P1,C1,APAC
2023-08-10 00:00:00,40.00,P3,C3,EMEA
2023-12-31 23:59:59,100.00,P2,C2,NA
"""

class SalesAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False, mode='w', suffix='.csv')
        self.tmp.write(SAMPLE_CSV)
        self.tmp.close()
        self.rows = read_sales_csv(self.tmp.name)

    def tearDown(self):
        os.unlink(self.tmp.name)

    def test_totals(self):
        cnt, total = total_count_and_amount(self.rows)
        self.assertEqual(cnt, 5)
        self.assertAlmostEqual(total, 175.5)

    def test_quarter_sums(self):
        q = aggregate_by_quarter(self.rows)
        self.assertAlmostEqual(q.get('2023-Q1', 0), 30.0)
        self.assertAlmostEqual(q.get('2023-Q2', 0), 5.5)
        self.assertAlmostEqual(q.get('2023-Q3', 0), 40.0)
        self.assertAlmostEqual(q.get('2023-Q4', 0), 100.0)

    def test_product_sums(self):
        p = aggregate_by_product(self.rows)
        self.assertAlmostEqual(p.get('P1', 0), 15.5)
        self.assertAlmostEqual(p.get('P2', 0), 120.0)
        self.assertAlmostEqual(p.get('P3', 0), 40.0)


if __name__ == "__main__":
    unittest.main()
