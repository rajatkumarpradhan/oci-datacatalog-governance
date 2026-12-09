import json
import unittest

from audit import metadata_governance_auditor as auditor

GOOD = {
    "catalog": {"private_endpoint": True, "metastore": True},
    "asset": {"type_key": "DATABASE", "harvested": True},
    "columns": [
        {"name": "order_id", "tags": ["BUSINESS_KEY"]},
        {"name": "customer_email", "tags": ["PII"]},
        {"name": "total_amount", "tags": ["FINANCE"]},
    ],
    "glossary": {"linked_columns": 3, "total_columns": 3},
    "connection": {"type_key": "ORACLE_ADB", "properties": {"username": "ADMIN"}},
}


def good():
    return json.loads(json.dumps(GOOD))


class TestHandle(unittest.TestCase):
    def test_invalid_json(self):
        self.assertEqual(auditor.handle("{nope")["error"], "invalid JSON")

    def test_non_object(self):
        self.assertEqual(auditor.handle("[1]")["error"], "document must be a JSON object")

    def test_good_passes(self):
        out = auditor.handle(json.dumps(GOOD))
        self.assertTrue(out["ok"])
        self.assertEqual(out["verdict"], "pass")
        self.assertEqual(out["findings"], [])


class TestCatalogAndAsset(unittest.TestCase):
    def test_public_endpoint(self):
        c = good()
        c["catalog"]["private_endpoint"] = False
        self.assertTrue(any("private endpoint" in f for f in auditor.audit_config(c)))

    def test_no_metastore(self):
        c = good()
        c["catalog"]["metastore"] = False
        self.assertTrue(any("metastore" in f for f in auditor.audit_config(c)))

    def test_bad_asset_type(self):
        c = good()
        c["asset"]["type_key"] = "SPREADSHEET"
        self.assertTrue(any("type_key" in f for f in auditor.audit_config(c)))

    def test_not_harvested(self):
        c = good()
        c["asset"]["harvested"] = False
        self.assertTrue(any("harvested" in f for f in auditor.audit_config(c)))


class TestColumns(unittest.TestCase):
    def test_pii_untagged(self):
        c = good()
        c["columns"][0]["name"] = "customer_phone"
        self.assertTrue(any("PII" in f for f in auditor.audit_config(c)))

    def test_empty_columns(self):
        c = good()
        c["columns"] = []
        self.assertIn("columns must be a non-empty JSON array", auditor.audit_config(c))

    def test_column_not_object(self):
        c = good()
        c["columns"][0] = "order_id"
        self.assertTrue(any("JSON object" in f for f in auditor.audit_config(c)))


class TestGlossaryAndConnection(unittest.TestCase):
    def test_low_coverage(self):
        c = good()
        c["glossary"]["linked_columns"] = 1
        self.assertTrue(any("cover at least" in f for f in auditor.audit_config(c)))

    def test_count_mismatch(self):
        c = good()
        c["glossary"]["total_columns"] = 9
        self.assertTrue(any("match the column count" in f for f in auditor.audit_config(c)))

    def test_credential_in_properties(self):
        c = good()
        c["connection"]["properties"]["password"] = "s3cret"
        self.assertTrue(any("Vault" in f for f in auditor.audit_config(c)))

    def test_empty_properties(self):
        c = good()
        c["connection"]["properties"] = {}
        self.assertIn("connection must declare properties", auditor.audit_config(c))


if __name__ == "__main__":
    unittest.main()
