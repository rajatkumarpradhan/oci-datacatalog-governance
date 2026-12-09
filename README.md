# oci-datacatalog-governance

Metadata governance on **OCI Data Catalog**: a catalog attached to a private
endpoint, an Object Storage **metastore** for external and managed table
locations, a registered database **data asset** with a connection that carries
no credentials, and a least-privilege IAM policy for data stewards. Plus a
dependency-free Python auditor that checks a governance document against
catalog guardrails.

## Deployment status (read this first)

Nothing in this repo has been applied to a live OCI tenancy. What has actually
run, in CI and locally:

- 23 Python unit + hygiene tests (`python -m unittest discover -s tests`)
- `terraform fmt -check -recursive`, `init -backend=false`, `validate`
- 7 offline `terraform test` runs against a mocked provider (no cloud calls)

The Python auditor runs offline against JSON documents. The bundled
`audit/sample_catalog_config.json` is a SIMULATED, hand-written sample, clearly
labeled as such. Real deployment waits on tenancy credentials and explicit
approval; see the bottom of this README.

## Architecture

```
VCN + private subnet (no internet ingress, no public IPs)
        |  catalog private endpoint (dns zone catalog.example.com)
        v
Data Catalog (governance-catalog)  ---->  Metastore (external + managed
        |                                  table locations on Object Storage)
        |  harvests
        v
Data asset (DATABASE) + connection (ORACLE_ADB, username only, no secret)

IAM: data-stewards group -> data-catalogs / data-assets / connections (compartment scoped)
```

| Module | Resources |
|---|---|
| `network` | VCN + private subnet |
| `storage` | private Object Storage bucket for metastore locations |
| `catalog` | catalog private endpoint, catalog, metastore |
| `assets` | database data asset + ADB connection (no credential in properties) |
| `iam` | 4-statement policy scoped to the compartment |

## Python tool: metadata governance auditor

`audit/metadata_governance_auditor.py` validates a governance document: private
catalog endpoint, metastore configured, asset harvested, PII-looking columns
tagged PII, glossary coverage of at least 80%, and no credentials in connection
properties. Pure standard library, no OCI SDK.

```sh
python audit/metadata_governance_auditor.py < audit/sample_catalog_config.json
```

## CI

GitHub Actions (`.github/workflows/ci.yml`) runs the Python test matrix
(3.10-3.12) and the Terraform gates above. Everything runs with no cloud
credentials.

## Real deployment path (not done yet)

1. Fill `terraform/environments/dev/terraform.tfvars` from `.example` (never commit it).
2. `terraform -chdir=terraform/environments/dev init && apply` with your own tenancy.
3. Harvest the data asset and confirm the metastore resolves the bucket paths.
4. Only after a verified `apply` may anyone claim this is deployed. No Oracle
   confidential code or customer data is used anywhere in this repo.
