# Rescoping check 3 after the benchmark froze

`scripts/17_self_check.py` check 3 asserted, in its own words, that "no Medugu
sequence was ever downloaded". It verified this by looking for `GCA_*.fna` in
`.cache/genomes/`, the benchmark's reference cache.

With the benchmark frozen and the Nigerian phase begun, 16 Medugu *K. pneumoniae*
assemblies were downloaded into `.cache/medugu_kp/`. The check went on passing,
because it searches a directory those files are not in.

A check that passes while asserting something false is worse than no check. It
would tell a later reader, or a reviewer reading the self-check output as
evidence, that no Nigerian sequence had ever been fetched, when 16 had.

## What was changed

The wording, and only the wording, plus one reporting line.

| Before | After |
|---|---|
| "no Medugu accession appears in any analysis cache" | "no Medugu accession appears in any benchmark cache" |
| "no Medugu sequence was ever downloaded" | "no Medugu sequence sits in the benchmark genome cache" |
| "the only Medugu data held is accessions and scaffold lengths" | "the pre-freeze Medugu table still holds only accessions and lengths" |

The search itself is unchanged in effect, and `abricate2021_1500` was added to the
list of benchmark caches searched, which it should have been in already. A line
was added that prints which phase the run is in and how many Nigerian assemblies
are present. That line reports; it cannot pass or fail.

## What was not changed

No rule definition, no classifier setting, no degradation parameter, no seed, no
reported quantity. The benchmark's 26 checks still number 26 and still pass. The
frozen release at tag `benchmark-frozen`, commit
`ebc542528b03b571e5a3211381386d0dec74ef8b`, preserves the pre-freeze wording, so
the original assertion remains inspectable as it stood when it was true.

## Why this is not an amendment to the frozen protocol

BENCHMARK_FROZEN.md forbids reopening rule definitions, classifier settings, the
degradation model and the seed. A verification script's description of what it
verifies is none of those. The claim the benchmark rests on, that nothing Nigerian
entered its computation, is unchanged and is now stated at the scope at which it
is true and checkable.
