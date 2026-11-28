# Exact arithmetic audit: threshold 2048

Generated 2026-11-28T23:17:17.560296+00:00. No current Lean source changed.

The condition 2048 divides a suffices for the standalone prime exclusion below87515. A seed prime must be1 modulo4096 by the same elementary order argument. The following list exhausts that residue class below the strict cutoff. The value1 is not prime.

## Prime cases and period certificates

| p | 2^16 mod p | 2^256 mod p | r=2^2048 mod p | odd t | r^t mod p |
|---:|---:|---:|---:|---:|---:|
|12289|4091|997|6048|3|1|
|40961|24575|19252|5114|5|1|
|61441|4095|28451|49200|5|1|
|65537|65536|1|1|1|1|
|86017|65536|27069|51331|21|1|

Each listed p was checked by exact trial division through floor(sqrt(p)). All staged equalities were checked with Python integer modular exponentiation. The existing staging pattern suffices: apply power16 to the first residue, power8 to the second, then the displayed odd power t. These are arithmetic certificates, not newly compiled Lean results.

## Composite residue-class cases

| j | p=1+4096j | divisor | cofactor |
|---:|---:|---:|---:|
|1|4097|17|241|
|2|8193|3|2731|
|4|16385|5|3277|
|5|20481|3|6827|
|6|24577|7|3511|
|7|28673|53|541|
|8|32769|3|10923|
|9|36865|5|7373|
|11|45057|3|15019|
|12|49153|13|3781|
|13|53249|7|7607|
|14|57345|3|19115|
|17|69633|3|23211|
|18|73729|17|4337|
|19|77825|5|15565|
|20|81921|3|27307|

Coverage ends at j=21:86017<87515, whereas j=22 gives90113>=87515.

## Why1024 is insufficient for this standalone exclusion

The prime12289 is below87515 and2^3072≡−1(mod12289), with3072=3·1024. Two further checked witnesses are(p,a)=(40961,5120) and(86017,21504). All three residues equal p−1.

These witnesses concern the standalone prime/seed statement only. They do not supply actual unitary-perfect numbers or refute any full target, and no optimality claim beyond the checked4096,2048,1024 powers is made.

## Alternative staging requested by the formalizer

| p | r16 | r128=r16^8 mod p | r2048=r128^16 mod p | odd t |
|---:|---:|---:|---:|---:|
|12289|4091|6606|6048|3|
|40961|24575|28871|5114|5|
|61441|4095|26458|49200|5|
|65537|65536|1|1|1|
|86017|65536|46805|51331|21|

All these staged residues were independently checked. Both proposed staging patterns use evaluated exponents at most21.
