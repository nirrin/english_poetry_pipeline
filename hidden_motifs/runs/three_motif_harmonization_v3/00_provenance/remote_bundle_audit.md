# Remote bundle and protocol audit

A first 120-case common run completed, but its actual Stage B request bodies and run manifest carried prompt SHA-256 `e0bd814f3cb5433c9e1eb037affe14c9d16470dc6721863583cb3420eeee7764`; the intended corrected local prompt was `7d50b09fdd29619b9fa069643655c1e6b7e89d4e07edd7684241eb33fd98dd07`. Because the request content did not match the intended freeze, the run and its associated smoke/benchmark outputs were moved to `superseded_old_prompt_hash/` and are excluded from v3 findings.

A new remote staging directory was created without deleting prior artifacts. The sanitized bundle was transferred with checksum comparison; remote `sha256sum -c SHA256SUMS` passed. The remote source prompt hash and runner hash were checked directly and matched the frozen local files. Remote Docker tests passed 20/20. The corrected smoke and benchmark manifests and raw requests show Stage B prompt hash `7d50b09fdd29619b9fa069643655c1e6b7e89d4e07edd7684241eb33fd98dd07`. The new 120-case run is in `03_common/output_frozen/` and is the only common output eligible for analysis.

No reader keys or `.env` content was included in either remote bundle. The first completed but superseded output remains preserved losslessly for audit; it must not be pooled or cited as the frozen common result.
