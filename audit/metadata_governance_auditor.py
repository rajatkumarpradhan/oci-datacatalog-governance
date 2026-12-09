"""Data Catalog metadata governance auditor (dependency-free).

Checks a metadata governance document (JSON) against catalog guardrails:
private catalog endpoint, metastore configured, data asset harvested, every
PII-looking column carrying a PII tag, glossary coverage of at least 80% of
columns, and no credentials in connection properties. Runs offline; input
shape:

  {"catalog": {"private_endpoint": true, "metastore": true},
   "asset": {"type_key": "DATABASE", "harvested": true},
   "columns": [{"name": "email", "tags": ["PII"]},
               {"name": "order_id", "tags": ["BUSINESS_KEY"]}],
   "glossary": {"linked_columns": 9, "total_columns": 10},
   "connection": {"type_key": "ORACLE_ADB", "properties": {"username": "ADMIN"}}}

NOTE: this tool does not call OCI. The bundled sample is simulated,
hand-written data, clearly labeled.
"""

import json
import re
import sys

VALID_ASSET_TYPES = ("DATABASE", "OBJECT_STORAGE", "DATA_LAKE", "APPLICATION", "ORACLE_ADB")
PII_NAME_HINTS = ("email", "phone", "ssn", "dob", "address", "card", "iban", "passport")
SECRET_KEY_HINTS = ("password", "secret", "token", "apikey", "api_key", "private_key")
MIN_GLOSSARY_COVERAGE = 0.8


def validate_catalog(catalog):
    """Return problems with the catalog block."""
    if not isinstance(catalog, dict):
        return ["catalog must be a JSON object"]
    problems = []
    if catalog.get("private_endpoint") is not True:
        problems.append("catalog must attach a private endpoint")
    if catalog.get("metastore") is not True:
        problems.append("a metastore must be configured for the data lake locations")
    return problems


def validate_asset(asset):
    """Return problems with the asset block."""
    if not isinstance(asset, dict):
        return ["asset must be a JSON object"]
    problems = []
    if asset.get("type_key") not in VALID_ASSET_TYPES:
        problems.append("asset type_key must be one of %s" % (VALID_ASSET_TYPES,))
    if asset.get("harvested") is not True:
        problems.append("data asset must be harvested before governance checks count")
    return problems


def validate_columns(columns):
    """Return problems with the column list."""
    if not isinstance(columns, list) or not columns:
        return ["columns must be a non-empty JSON array"]
    problems = []
    for col in columns:
        if not isinstance(col, dict):
            problems.append("every column must be a JSON object")
            continue
        name = str(col.get("name", ""))
        tags = [str(t).upper() for t in col.get("tags", []) or []]
        if any(h in name.lower() for h in PII_NAME_HINTS) and "PII" not in tags:
            problems.append("column %r looks like PII but carries no PII tag" % name)
    return problems


def validate_glossary(glossary, columns):
    """Return problems with glossary coverage."""
    if not isinstance(glossary, dict):
        return ["glossary must be a JSON object"]
    problems = []
    linked = glossary.get("linked_columns")
    total = glossary.get("total_columns")
    if isinstance(linked, bool) or not isinstance(linked, int):
        return ["glossary linked_columns must be an integer"]
    if isinstance(total, bool) or not isinstance(total, int) or total < 1:
        return ["glossary total_columns must be a positive integer"]
    if isinstance(columns, list) and total != len(columns):
        problems.append("glossary total_columns must match the column count")
    coverage = linked / float(total)
    if coverage < MIN_GLOSSARY_COVERAGE:
        problems.append("glossary must cover at least %d%% of columns (got %.0f%%)"
                        % (int(MIN_GLOSSARY_COVERAGE * 100), coverage * 100))
    return problems


def validate_connection(connection):
    """Return problems with the connection block."""
    if not isinstance(connection, dict):
        return ["connection must be a JSON object"]
    problems = []
    props = connection.get("properties")
    if not isinstance(props, dict) or not props:
        return ["connection must declare properties"]
    for key in props:
        if any(h in str(key).lower() for h in SECRET_KEY_HINTS):
            problems.append("connection property %r looks like a credential; use Vault" % key)
    return problems


def audit_config(cfg):
    """Audit a parsed governance document and return a list of findings."""
    findings = []
    findings.extend(validate_catalog(cfg.get("catalog", {})))
    findings.extend(validate_asset(cfg.get("asset", {})))
    findings.extend(validate_columns(cfg.get("columns", [])))
    findings.extend(validate_glossary(cfg.get("glossary", {}), cfg.get("columns")))
    findings.extend(validate_connection(cfg.get("connection", {})))
    return findings


def handle(raw):
    """Entry point: raw JSON document -> result dict."""
    try:
        cfg = json.loads(raw)
    except (TypeError, ValueError):
        return {"ok": False, "error": "invalid JSON"}
    if not isinstance(cfg, dict):
        return {"ok": False, "error": "document must be a JSON object"}
    findings = audit_config(cfg)
    return {
        "ok": True,
        "verdict": "pass" if not findings else "fail",
        "findings": findings,
    }


if __name__ == "__main__":
    data = sys.stdin.read()
    print(json.dumps(handle(data), indent=2, sort_keys=True))
