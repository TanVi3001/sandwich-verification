# MA Thesis dataset repository access audit — 2026-11-01

## Result

The thesis is a credible pointer to a potentially useful historical candidate export, but the cited repository cannot currently be acquired from the public URL. The thesis appendix identifies `https://github.com/MaMwWun/MAThesis` and says it contains `sandwich_results.json` plus scraped ZeroMEV data for blocks 14,444,725–16,700,000. A read-only check on 2026-11-01 found that the GitHub repository page, GitHub REST repository endpoint, raw `main/README.md`, and `git ls-remote` all return repository-not-found/HTTP 404. No repository metadata, commit, tree, file size, license, or artifact checksum can therefore be pinned. The Internet Archive CDX index lists a 2024 capture of the GitHub root and a GitHub-rendered thesis PDF, but no captured `raw.githubusercontent.com` or GitHub API paths were returned; replay of the root capture was blocked by the archive's bot-traffic control. The archive listing does not establish that the dataset files were preserved.

The thesis describes its sandwich script as adapted from Weintraub et al. and its separate ZeroMEV scrape as comparison data. It also describes its own sandwich heuristic. The artifacts would thus be candidate nominations or detector outputs, not independent ground truth. The stated block range spans the pre-Merge portion 14,444,725–15,537,393 and post-Merge portion beginning at 15,537,394; any future import would need to filter and separately provenance-tag the compatible pre-Merge interval.

## Audit actions

- Read the thesis appendix describing code/data and ranges.
- Checked the exact GitHub URL in the browser and through GitHub REST.
- Checked the raw README and Git remote refs.
- Checked Internet Archive CDX records for the repository, raw-content, and API path patterns; the root listing exposed only the repository page and thesis PDF capture. Attempted read-only replay of the root snapshot, which the archive denied as suspected bot traffic.
- Did not clone, download, authenticate, or import any rows because each public endpoint returned not found.

## Decision

`UNAVAILABLE_REPOSITORY_404_NO_ARTIFACT`. This lead adds zero candidate rows, zero scope results, zero replay results, and zero labels. It does not change holdout counts or source-independence status. The prior source-search conclusion remains bounded: this audit found another documented lead, but could not retrieve it; it does not establish that no usable source exists elsewhere.

## Sources

- Sebastian Wunderlich, *Current State of MEV in the Ethereum Ecosystem*, appendix B, which names the GitHub repository and describes the artifacts and block range: [thesis PDF](https://monami.hs-mittweida.de/files/14643/14643.pdf).
- Cited repository URL, which returned 404 during this audit: [MaMwWun/MAThesis](https://github.com/MaMwWun/MAThesis).

Machine-readable details: [audit manifest](../data/manifests/ma-thesis-dataset-repository-access-audit-20261101.json).
