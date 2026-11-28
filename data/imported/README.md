# Imported research catalogues

This directory contains attributed **source records**. The same scientific question can appear in several sources, and a record can belong to several subjects. Counts describe those appearances; they are not counts of distinct discoveries or currently open questions.

The import retains source-reported settled, partially solved, proposed, archived and unknown statuses. Every imported record has `verification.state = "unverified"`. A source-supplied Lean statement or proof does not register a target with this site's proof desk.

## Files and reproducibility

Each `<sourceKey>.manifest.json` is the inventory and revision lock for one source. Git sources use an exact commit; website sources use a digest of their cached input snapshots. Read the manifest's `limitations` and `complete` fields to understand its coverage.

Published snapshots normally use bounded archives:

```text
source.manifest.json
source.part-00001.jsonl.gz
source.part-00002.jsonl.gz
```

`archives` lists each filename, record count, compressed SHA-256 and uncompressed payload SHA-256 in order. The manifest's `importedCount` and `payloadSha256` cover the complete source. Each archive contains whole JSONL records and has deterministic gzip metadata. Source IDs, record order and uncompressed bytes are preserved when sharding. The manifest, rather than a directory glob over gzip filenames, determines the files to read.

Individual adapters initially write `<sourceKey>.jsonl.gz` and its manifest. The loader also accepts this form. Sharding replaces it only after validating the complete input and preparing all replacement archives. Re-sharding removes stale generated part files belonging to that source.

## Common record fields

| Field | Meaning |
| --- | --- |
| `id` | A namespaced catalogue ID beginning with `ext-<sourceKey>-`. |
| `sourceId`, `sourceKey`, `source` | Stable source identity, import key and display name. |
| `sourceUrl`, `sourceRepository`, `sourceRevision` | Original source link and pinned provenance. |
| `title`, `statement`, `statementFormat` | Source title and permitted statement text, with its original format. |
| `disciplines`, `fields`, `tags` | Subject classification, narrower topics and source tags. |
| `recordType` | Research question, proposal, formalization task, benchmark or research agenda. |
| `researchStatus`, `sourceStatus` | Normalized source status and its source label. These are independent of local verification. |
| `rights` | Licence, attribution and `full-text` or `metadata-only` mode. |
| `verification` | The relevant verification method; imported assertions always remain unverified. |
| `formalization` | Optional source-provided Lean files, exact targets, toolchain, dependency revision and scope. |
| `sourceMetadata` | Additional source-specific factual provenance and qualifications. |

The allowed subjects, record types and statuses are defined in `../catalogue-taxonomy.json`. The build and detail API add the common `problemSpec` structure. Missing assumptions, definitions and quantifiers remain explicitly unextracted; an empty list never certifies that there are no hypotheses.

For `metadata-only` records, statements remain empty. This restriction also covers embedded formal target text. Descriptive paragraphs are not republished in status or provenance fields. Original statements and discussions remain available through source links. Licence notices for copied material are retained in `licenses/` and, for native Lean snapshots, alongside the copied files under `corpus/`.

## Refreshing local snapshots

Python adapters require PyYAML and lxml. They read source data and do not execute upstream research scripts or proof builds.

The default orchestration command uses existing local source checkouts and cached website snapshots:

```sh
python scripts/catalogue/sync.py \
  --sources-root /path/to/catalogue-sources \
  --snapshots-root /path/to/external-snapshots \
  --output-dir data/imported
```

Source checkout directories use `<owner>__<repository>`. `--source <key>` can be repeated to limit the import. `--fetch` creates missing clones at the recorded revisions and lets the science adapter download missing public snapshots. It never resets existing checkouts or overwrites cached website inputs. Large NLA sources use the trusted adapter's sparse source selection; object-reading adapters do not require a checkout. Offline child adapters disable Git's implicit lazy fetching.

The orchestrator rejects a checkout at a different revision, changed website snapshot digests, changed record counts and changed normalized payloads for an already sharded source. Existing sharded layouts are reproduced. New outputs are staged and checked before replacing published files.

For an intentional source update, run its adapter directly against the new inputs and review the resulting data, source status, rights and manifest changes. Then generate the bounded publication layout:

```sh
python scripts/catalogue/shard.py --output-dir data/imported
```

The defaults are at most 512 KiB compressed and 1,000 records per part. `--source`, `--max-bytes` and `--max-records` are available. A single record that cannot fit the requested byte limit causes an explicit error; records are never truncated or dropped.

## Validation and build

Validate the complete corpus without retaining its statements in memory:

```sh
node --input-type=module -e "import {loadImportsAsync} from './scripts/catalogue/load_imports.mjs'; const r = await loadImportsAsync(process.cwd(), {collect:false}); console.log(r.rowCount, r.manifests.length)"
```

Run importer and catalogue invariants:

```sh
python -m unittest discover -s tests/catalogue -p 'test_*.py'
node --test tests/catalogue/test_catalogue.mjs
```

The JavaScript tests use Node's built-in SQLite module (Node 22.13 or newer) to exercise the production multipart excerpt query. They also check the real proof generators, source/manifest revision matching, content rights, shard integrity and score sorting. Set `CATALOGUE_SKIP_CORPUS=1` to run only their small fixtures while another memory-intensive build is active.

`node scripts/build_data.mjs` rebuilds compact list cards, coverage summaries and D1 SQL. Import loading and SQL writing are streamed to avoid retaining duplicate full-source buffers. The existing application build commands then compile the UI.
