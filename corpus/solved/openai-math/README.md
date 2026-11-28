# OpenAI mathematics result corpus

This directory preserves the source context for the **375 result-family records**
imported from [`openai/math`](https://github.com/openai/math), pinned at
`3344da59991ed94f9ba711217b29c1d760badfa6`.

The current manuscript map contains **730 manuscripts**. Families are the
catalogue unit: companion papers, alternative proofs and helper lemmas do not
become additional independent research problems. Source family identifiers are
retained; the numbered range has gaps and extends through 380.

## Status and formalization scope

These entries are in the catalogue's **solved result category**. This records
their presentation as results in the source collection. It is not an independent
claim that the manuscripts or their full headlines have been proved.

The upstream formalization catalogue explicitly has `review.status: unchecked`
and `status.scope: Partial progress.` Every imported record retains
`verification.state: unverified` and formalization review `unreviewed`.
No Lean build, Comparator run, dependency audit or mathematical statement review
was performed as part of this import.

The pinned snapshot contains:

| Source object | Count | How it is retained |
| --- | ---: | --- |
| Result families | 375 | One searchable catalogue record per family. |
| Manuscripts in the current map | 730 | Complete titles, abstracts, pinned links and family membership. |
| Family formalization scope documents | 248 | Exact scope text, copied Markdown and source links. |
| Manuscripts listed in `formalization.yaml` | 186 | Original YAML; 184 exact paths are in the current manuscript map, with two historical paths retained separately. |
| Declared main-result targets | 225 | 224 associated through explicit scope links; one historical target retained separately in the manifest and provenance. |
| Comparator configurations linked by scope docs | 425 | Configuration JSON, statement modules and source solution modules. |
| Source Lean files | 189,310 | Full source tree preserved through the pinned `upstream` Git submodule. |

A scope document does not establish that its entire family or every associated
manuscript is formalized. The import retains explicit limitations and omitted
results from each document. In particular, older source declarations can prove
a weaker bound than a current family headline.

**Comparator statement modules and solution modules have different roles.**
Comparator statements may deliberately contain `sorry` placeholders, and can
include the full definitions and assumptions that specify the comparison.
Those placeholders are not treated as proof artifacts. Separate solution
implementations, permitted-axiom lists and the exact source environment remain
available for review.

## Layout

- `LICENSE` is the upstream Apache 2.0 licence. Original notices in source files
  are preserved.
- `provenance.json` records the revision, file hashes, roles, counts and the one
  main-result target not linked by a current scope document.
- `source/` contains 1,590 selected source files (about 18.6 MB of file contents):
  scope documents, comparator statements/configurations, documented solution
  modules, the manuscript map, toolchain and dependency configuration, and
  compatibility patches. All are copied without modification or execution.
- `upstream/` is a Git submodule pinned to the complete source revision. Its
  tree preserves all remaining proof dependencies, module definitions,
  manuscript sources and original build configuration. The parent repository
  stores the Git link; a complete working-tree checkout is optional.

The selected copy is an inspection bundle, not a standalone build project.
Statements' imports and the source's dependency lockfile still matter. A file
larger than the adapter's copy limit remains addressed through the pinned Git
tree rather than being truncated. `provenance.json` distinguishes those storage
modes explicitly.

## Inspect one family without checking out the whole library

The source library contains many helper files. A filtered clone and sparse
checkout can materialize only the modules you want to inspect. For example,
from a directory outside this catalogue checkout:

```sh
git clone --filter=blob:none --no-checkout https://github.com/596050/math.git openai-math-inspection
git -C openai-math-inspection sparse-checkout init --cone
git -C openai-math-inspection sparse-checkout set \
  lean/docs lean/ComparatorChallenges lean/OAI/NumberTheory/DirichletL
git -C openai-math-inspection checkout --detach 3344da59991ed94f9ba711217b29c1d760badfa6
```

This example retrieves an inspection subset for family 003. It does not promise
to materialize every transitive dependency needed to compile it. Use the full
pinned tree and its upstream dependency configuration when carrying out a
separate verification. Merely checking out the files does not run a verifier.

To regenerate this bundle and the catalogue input without checking out the
source working tree:

```sh
python3 scripts/catalogue/import_openai_math.py \
  --sources-root ../catalogue-sources --output-dir data/imported
```

The adapter expects the pinned Git repository at
`../catalogue-sources/openai__math` and reads committed blobs directly. The
normalized dataset is `data/imported/openai-math.jsonl.gz`; its companion
manifest provides exact extraction counts and the remaining provenance notes.
