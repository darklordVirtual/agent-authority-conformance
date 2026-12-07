# Archived release provenance

Use the [project DOI](https://doi.org/10.5281/zenodo.24954774) for general references and the [version DOI](https://doi.org/10.5281/zenodo.24954775) when citing this source snapshot.

| Field | Value |
| --- | --- |
| Version DOI | [10.5281/zenodo.24954775](https://doi.org/10.5281/zenodo.24954775) |
| GitHub tag | [`research-archive-2026-12-07`](https://github.com/darklordVirtual/agent-authority-conformance/releases/tag/research-archive-2026-12-07) |
| Source commit | [`4e1d4c636ab0d0f473ad33281e9d85aba9314bc3`](https://github.com/darklordVirtual/agent-authority-conformance/commit/4e1d4c636ab0d0f473ad33281e9d85aba9314bc3) |
| License | Apache-2.0. See the license and notices at the source commit for scope. |

## Verify a file

In a clone of this repository, resolve the published tag and compare the result to the full source commit above. Set `artifact_path` to a repository-relative file path, then compute the SHA-256 of the raw Git blob. Use the same algorithm on the extracted file from the Zenodo archive or third-party package. Hash the files directly, without normalizing line endings or reformatting them.

```bash
set -o pipefail
git rev-parse 'refs/tags/research-archive-2026-12-07^{commit}'
artifact_path=LICENSE  # Replace with the file to verify.
git show "4e1d4c636ab0d0f473ad33281e9d85aba9314bc3:$artifact_path" | sha256sum
```

## Document attribution

For each relevant match, record the version DOI, source commit and path, downstream package and version or commit and path, date observed, and hashes for both files. Preserve the original bytes and applicable notices. For changed files, record the diff and identify which portions match. Matching bytes establish file identity. Record license and attribution observations separately, with links to the relevant notices and package metadata.

## Reference file digests

SHA-256 of the raw Git blobs at the source commit. This list covers the reference files below.

```text
0c2296df49652ad2ff6791f5fb8e80708ec4f07a773eabff7d98abc86e899751  LICENSE
b18e84c5a6698d442e8fe168efe46dd0f12bf6647cbfb5f94ab694ce7f6a49f8  README.md
```
