# Unsolved research catalogue expansion — 28 November 2026

This addition contains **34 reviewed source records from six primary-source collections**: **nine research questions and 25 research agendas**. The records cover scattering theory, oscillator-chain kinetics, quantum complexity, quantum deletion codes and quantum many-body systems.

The counts describe source observations. An author's grouped question or research direction remains one record; these are not asserted to be 34 mathematically distinct atomic conjectures. The complete observations, source registry, status reviews and exclusion decisions are in [`observations.json`](../../catalogue/snapshots/unsolved-2026-11-28/observations.json). Reproducible validation and duplicate-review results are in [`audit.json`](../../catalogue/snapshots/unsolved-2026-11-28/audit.json).

## Added sources

| Source | Records | Research questions | Research agendas | Reuse |
|---|---:|---:|---:|---|
| [Soffer: scattering and inverse scattering](https://arxiv.org/abs/2408.14269v1) | 14 | 5 | 9 | CC-BY-4.0 |
| [Germain–La–Menegaki: oscillator-chain kinetics](https://arxiv.org/abs/2606.01358v1) | 9 | 1 | 8 | CC-BY-4.0 |
| [Grewal–Rudolph: quantum complexity](https://drops.dagstuhl.de/storage/00lipics/lipics-vol374-icalp2026/html/LIPIcs.ICALP.2026.103/LIPIcs.ICALP.2026.103.html) | 4 | 1 | 3 | CC-BY-4.0 |
| [Hagiwara: quantum deletion codes](https://globals.ieice.org/en_transactions/fundamentals/10.1587/transfun.2024TAI0001/_f) | 1 | 1 | 0 | Metadata only |
| [Andrei–Lemm–Movassagh: Motzkin and Fredkin chains](https://arxiv.org/html/2204.04517v2) | 2 | 1 | 1 | CC-BY-4.0 |
| [Oberwolfach: correlated quantum systems](https://ems.press/content/serial-article-files/51350) | 4 | 0 | 4 | CC-BY-SA-4.0 |
| **Total** | **34** | **9** | **25** | **33 licensed adaptations; 1 metadata record** |

### Status and formalization

- **33 records retain source-reported open status.** Each records the source edition, exact section or item, review date, searches or follow-up evidence, and a scoped conclusion. A failed search for a solution does not certify openness.
- **One record is `partially-solved`:** the Oberwolfach bosonic propagation-bounds agenda. The [July 2026 Kuwahara–Lemm paper](https://link.springer.com/article/10.1007/s00023-026-01733-9) gives stronger results under stated symmetry, interaction and initial-state assumptions. The original workshop status remains available alongside the dated correction.
- **Eight records contain precise informal statements.** They still need expert statement review and translation. The ninth research question, Hagiwara's Problem 22 in §5.3, is metadata only; its source is linked and no source problem text is redistributed.
- **26 records have `statement-needed` formalization stage:** the 25 agendas and the metadata-only question. Agendas retain the unresolved choices of model, function space, boundary conditions, parameters or success criterion.
- Every record has `verification.method = "none"`, `verification.state = "unverified"`, `compiled = false` and `proofDispatchReady = false`. Importing these records neither compiles a proof nor closes an existing target.

The `research-question` classification preserves a bounded mathematical question, including any grouped subquestions in the original. It does not assert that the record is already an atomic agent proof task.

## Scope decisions that affect solving

### Scattering

[Soffer's arXiv v1 review](https://arxiv.org/html/2408.14269v1) contributes the five numbered groups in §15.1, five in §15.2 and four in §16. Five records specify explicit model or operator questions; nine are retained as agendas. The separate Quantum Ping Pong question is already represented by `ext-aim-445` and is excluded here. Restricted inverse-boundary uniqueness results do not settle the stated full-space scattering questions.

### Oscillator chains

[The May 2026 review](https://arxiv.org/abs/2606.01358v1) contributes all eight unnumbered bullets in §14 and one explicitly scoped conjectural classification from §7.2. HTML element IDs identify the bullets without inventing author-assigned problem numbers.

The specific classification target fixes `0 < delta < 1/2` and `omega_delta(p) = sqrt(1 - 2 delta cos(p))` on `R / (2 pi Z)`, and asks whether the real `C1` collision-invariant space is precisely the span of `1` and `omega_delta`. This is a subcase of the broader source conjecture. The review's finite-dimensionality theorem is already known, and its coefficient-sign display is preserved as a curation issue rather than copied into the new question.

The full kinetic-time agenda excludes the [proved subkinetic expansion](https://arxiv.org/abs/2605.19308). The general regularity and attraction agendas also exclude [homogeneous near-equilibrium results](https://doi.org/10.1007/s00205-026-02223-2) and [October 2026 inhomogeneous small-perturbation results](https://arxiv.org/abs/2610.34636v1). Their assumptions and scope are recorded in the observations.

### Quantum complexity and deletion codes

[ICALP 2026 §6](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ICALP.2026.103) contributes its four original numbered groups. Question 3 is the specific completeness target for an existential-universal pure local-Hamiltonian problem, with the paper's definitions and promise conditions retained. The other groups remain agendas. In particular, Question 2 does not invent an equality between oracle complexity classes, and Question 4 keeps the efficiency, dimension and preservation conditions of the disentangler setting.

[Hagiwara's deletion-code review](https://globals.ieice.org/en_transactions/fundamentals/10.1587/transfun.2024TAI0001/_f) uses the label **Problem 22 twice**. The imported `22-section-5.3` record refers to the four-qubit permutation-invariance question; the different §5.4 Problem 22 is held for model review. No open reuse grant was established, so only source metadata and an editorial topic title are stored.

### Quantum many-body systems

[Andrei–Lemm–Movassagh's May 2026 revision](https://arxiv.org/html/2204.04517v2#S1.SS7) supplies its two prose directions. The specific gap question concerns integer spin `s >= 2` and each fixed `0 < t < 1`, with a gap uniform in chain length. The model reference for general spin is distinct from the paper's spin-one specialization. The Fredkin extension remains an agenda requiring a selected model and parameter regime. The outdated spin-one `t > 1` gapped conjecture from a 2022 table is excluded because the revised paper reports gaplessness.

Four selected agendas from [Oberwolfach Report 7/2025](https://ems.press/content/serial-article-files/51350) concern bosonic propagation bounds, a local high-density Hartree description in three dimensions, thermodynamic relative-entropy/free-energy control, and low-temperature Gibbs-state mappings. Four existing records from the same report occur in We-Solve imports and were excluded from this batch. Sharing a report or a subject does not establish equivalent statements.

## Duplicate and status review

The actual combined import loader accepted **55 source packs / 47,168 records**, including these 34 additions. Exact canonical-ID, normalized-title and exact source-URL checks against the **47,134 earlier imported records** found no collisions. Four primary-document identifier matches led to existing Oberwolfach records with different scopes from the selected additions; those exclusions are recorded explicitly.

A separate audit reconciled **62,940 native input occurrences into 62,788 retained native records**, including `data/extra3.json.gz` and its 152 repeated MathOverflow IDs. It found no canonical-ID, normalized-title, exact source-URL, arXiv/DOI identifier or selected-title text matches. The reconciliation matches the canonical loader. These are lexical and source-identity checks, not proof of semantic uniqueness.

Nearby questions retain **seven related-record links to five existing IDs**, without claiming equivalence. All related targets resolve in the consolidated catalogue now on `main`. The academic projector emits internal relation links only when the target is loaded. The audit also retains external URLs for the two Hagiwara near-matches.

The exclusion log also preserves useful rejected or deferred leads:

- FOCS 2024 quantum-learning questions, Aaronson's quantum-query list, Jacobs's quantum-control list and several AIM fluid/KPZ lists already have catalogue coverage.
- Two COLT 2026 open-problem candidates have later resolution claims: [non-adaptive one-bit mean estimation](https://ivanphlau.github.io/publication/nonadaptive_1bit_mean_est/) and [one-dimensional root anti-concentration](https://arxiv.org/abs/2608.01670). They were not added as new open records. No source claim was promoted to a locally verified solution.
- Hagiwara's insertion/deletion-equivalence question has a [later model-dependent resolution claim](https://arxiv.org/abs/2602.20635v4), so it is excluded from this batch.
- A reported 2026 two-dimensional Heisenberg free-energy result remains a status-review lead for an existing record; the source could not be fully retrieved during that check, so no solved status was applied.

## Reuse and reproducibility

Source versions, document hashes where available, original IDs, attribution, licence evidence and changes made in adaptation are retained in each source manifest and the observation snapshot. The input snapshot is sufficient for an offline rebuild; raw journal articles and preprints are not packaged.

The Soffer content uses the **CC BY 4.0 arXiv edition**. This is distinct from the journal edition's different licence. The four Oberwolfach adaptations remain **CC BY-SA 4.0**, including the corresponding editorial summaries in this guide; a repository software licence does not replace that content licence. Other redistributed adaptations here use CC BY 4.0. Hagiwara remains metadata only with `NOASSERTION` for a reuse grant.

Each source produces one deterministic gzip JSONL shard and a manifest with compressed/payload hashes. The importer rejects duplicate identities, revision drift, missing dated evidence, source-count drift, unlicensed statement redistribution, and claims of compiled or native proof-target status.

```bash
python3 scripts/catalogue/import_research_expansion.py
python3 scripts/catalogue/import_research_expansion.py --check
python3 tests/catalogue/test_research_expansion.py
```

The adapter uses only Python's standard library and does not fetch or execute upstream code. Regeneration is byte-for-byte reproducible and is idempotent under the shared catalogue sharder.

## Validation and integration

- All **seven** focused import/provenance tests pass, including actual shared-sharder idempotence for all six packs. After rebasing onto the merged catalogue, the complete suites pass: **114 Python catalogue tests, 38 JavaScript catalogue tests and 21 academic tests**.
- The actual streaming web loader validated the full combined corpus and accepted all 34 additions with empty native Lean/declaration fields.
- The full academic projector validated **109,956 canonical records** against semantic checks and JSON Schemas with **zero errors**, then regenerated all bounded archives and their checksums. The targeted 34-record check also confirms all seven new relation edges, the partial-progress correction, eight informal statements, 26 statement-needed records and the metadata-only reuse boundary.
- The website data build completed. All **34 new search cards** are present, and the **34 corresponding SQL detail records** reassemble to the imported statements with source revisions, metadata-only restrictions and unverified status preserved.
- The native and imported overlap audits are recorded with input hashes and their limitations.

The additions are based on the consolidated catalogue merged in PR #2 (`36b53a5ee7ac2186fb41e1216d0ca82f46f61043`). Existing imports are preserved, and the canonical academic archives and website data indexes are regenerated. This is a data/source expansion; repository publication does not deploy the website or certify any scientific proof.

## Record index

Source IDs below preserve source granularity. Section-based IDs for unnumbered prose are locators, not newly invented theorem numbers. Each link opens the primary source at the recorded location where available.

### Soffer: scattering and inverse scattering

| Source ID | Topic | Classification | Research status |
|---|---|---|---|
| `15.1 Problem 1` | [Recover the velocity of a moving potential from channel scattering data](https://arxiv.org/html/2408.14269v1#S15.SS1.p5.1) | Question | Source-reported open |
| `15.1 Problem 2` | [Recover a finite-duration potential perturbation from the scattering matrix](https://arxiv.org/html/2408.14269v1#S15.SS1.p11.1) | Question | Source-reported open |
| `15.1 Problem 3` | [Inverse scattering for periodic and quasiperiodic potentials](https://arxiv.org/html/2408.14269v1#S15.SS1.p13.1) | Agenda | Source-reported open |
| `15.1 Problem 4` | [Use a stationary auxiliary potential to reduce moving-target measurements](https://arxiv.org/html/2408.14269v1#S15.SS1.p15.1) | Agenda | Source-reported open |
| `15.1 Problem 5` | [Recover stationary and self-similar potential components from free-channel scattering](https://arxiv.org/html/2408.14269v1#S15.SS1.p17.1) | Question | Source-reported open |
| `15.2 Problem 1` | [Recover localized-state energies from free-to-free nonlinear scattering](https://arxiv.org/html/2408.14269v1#S15.SS2.p9.1) | Agenda | Source-reported open |
| `15.2 Problem 2` | [Recover nonlinear resonances and Fermi Golden Rule data from scattering](https://arxiv.org/html/2408.14269v1#S15.SS2.p19.1) | Agenda | Source-reported open |
| `15.2 Problem 3` | [Detect purely nonlinear interaction resonances in scattering data](https://arxiv.org/html/2408.14269v1#S15.SS2.p25.1) | Agenda | Source-reported open |
| `15.2 Problem 4` | [Construct a background potential that improves nonlinear inverse scattering](https://arxiv.org/html/2408.14269v1#S15.SS2.p26.1) | Agenda | Source-reported open |
| `15.2 Problem 5` | [Connect channel wave operators with transparency and transmission eigenvalues](https://arxiv.org/html/2408.14269v1#S15.SS2.p30.1) | Question | Source-reported open |
| `16 Problem 1` | [Exponential spatial decay of localized nonlinear and time-dependent solutions](https://arxiv.org/html/2408.14269v1#S16.p2.1) | Agenda | Source-reported open |
| `16 Problem 2` | [Characterize the scattering projection and lower-dimensional local decay](https://arxiv.org/html/2408.14269v1#S16.p4.1) | Question | Source-reported open |
| `16 Problem 3` | [Determine when nonlinear asymptotic states are exact solutions](https://arxiv.org/html/2408.14269v1#S16.p13.1) | Agenda | Source-reported open |
| `16 Problem 4` | [Recover immersed objects acoustically without reconstructing the ambient flow](https://arxiv.org/html/2408.14269v1#S16.p15.1) | Agenda | Source-reported open |

### Germain–La–Menegaki: oscillator-chain kinetics

| Source ID | Topic | Classification | Research status |
|---|---|---|---|
| `S14.I1.i1` | [Derive oscillator-chain kinetic equations on the full kinetic time scale](https://arxiv.org/html/2606.01358v1#S14.I1.i1) | Agenda | Source-reported open |
| `S14.I1.i2` | [Kinetic limits for randomly forced nonlinear oscillator chains](https://arxiv.org/html/2606.01358v1#S14.I1.i2) | Agenda | Source-reported open |
| `S14.I1.i3` | [Global regularity and attraction for the homogeneous oscillator-chain kinetic equation](https://arxiv.org/html/2606.01358v1#S14.I1.i3) | Agenda | Source-reported open |
| `S14.I1.i4` | [Global regularity and long-time behavior for the inhomogeneous kinetic equation](https://arxiv.org/html/2606.01358v1#S14.I1.i4) | Agenda | Source-reported open |
| `S14.I1.i5` | [Lowest regularity for local well-posedness of oscillator-chain kinetic equations](https://arxiv.org/html/2606.01358v1#S14.I1.i5) | Agenda | Source-reported open |
| `S14.I1.i6` | [Stationary kinetic states between unequal-temperature reservoirs](https://arxiv.org/html/2606.01358v1#S14.I1.i6) | Agenda | Source-reported open |
| `S14.I1.i7` | [Rigorous nondegenerate hydrodynamic limits of the kinetic wave equation](https://arxiv.org/html/2606.01358v1#S14.I1.i7) | Agenda | Source-reported open |
| `S14.I1.i8` | [Nonlinear hydrodynamic limits when the collision operator is degenerate](https://arxiv.org/html/2606.01358v1#S14.I1.i8) | Agenda | Source-reported open |
| `S7.SS2.p2.1` | [Classify C1 collision invariants for pinned nearest-neighbor dispersion](https://arxiv.org/html/2606.01358v1#S7.SS2.p2.1) | Question | Source-reported open |

### Grewal–Rudolph: quantum complexity

| Source ID | Topic | Classification | Research status |
|---|---|---|---|
| `1` | [Complete problems beyond the pure quantum polynomial hierarchy](https://drops.dagstuhl.de/storage/00lipics/lipics-vol374-icalp2026/html/LIPIcs.ICALP.2026.103/LIPIcs.ICALP.2026.103.html#S6) | Agenda | Source-reported open |
| `2` | [Relationship between NP with a QMA oracle and QMA with a QMA oracle](https://drops.dagstuhl.de/storage/00lipics/lipics-vol374-icalp2026/html/LIPIcs.ICALP.2026.103/LIPIcs.ICALP.2026.103.html#S6) | Agenda | Source-reported open |
| `3` | [Completeness of existential-universal pure local Hamiltonian](https://drops.dagstuhl.de/storage/00lipics/lipics-vol374-icalp2026/html/LIPIcs.ICALP.2026.103/LIPIcs.ICALP.2026.103.html#S6) | Question | Source-reported open |
| `4` | [Stronger dimension-independent disentanglers with nearly pure outputs](https://drops.dagstuhl.de/storage/00lipics/lipics-vol374-icalp2026/html/LIPIcs.ICALP.2026.103/LIPIcs.ICALP.2026.103.html#S6) | Agenda | Source-reported open |

### Hagiwara: quantum deletion codes

| Source ID | Topic | Classification | Research status |
|---|---|---|---|
| `22-section-5.3` | [Permutation invariance of four-qubit single-deletion codes](https://globals.ieice.org/en_transactions/fundamentals/10.1587/transfun.2024TAI0001/_f) | Question (metadata only) | Source-reported open |

### Andrei–Lemm–Movassagh: Motzkin and Fredkin chains

| Source ID | Topic | Classification | Research status |
|---|---|---|---|
| `section-1.7-first` | [Uniform gap for higher-spin area-weighted Motzkin chains](https://arxiv.org/html/2204.04517v2#S1.SS7) | Question | Source-reported open |
| `section-1.7-second` | [Extension of the Motzkin gap methods to Fredkin chains](https://arxiv.org/html/2204.04517v2#S1.SS7) | Agenda | Source-reported open |

### Oberwolfach: correlated quantum systems

| Source ID | Topic | Classification | Research status |
|---|---|---|---|
| `open-session-section-1.1` | [Improved bosonic information and particle propagation bounds](https://ems.press/content/serial-article-files/51350) | Agenda | Partial progress |
| `open-session-section-2.1` | [Local Hartree approximation for extended high-density bosons](https://ems.press/content/serial-article-files/51350) | Agenda | Source-reported open |
| `open-session-section-3` | [Thermodynamic relative-entropy estimates for perturbative free energy](https://ems.press/content/serial-article-files/51350) | Agenda | Source-reported open |
| `wessel-section-3` | [Low-temperature Gibbs-state mappings uniform in inverse temperature](https://ems.press/content/serial-article-files/51350) | Agenda | Source-reported open |
