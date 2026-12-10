#!/usr/bin/env python3
"""Fragmentation model: degrade a closed genome to a target contig count and N50.

Three components, described in data/FRAGMENTATION_MODEL.md:

  A   repeat-associated breaks, with each repeat family collapsed to one copy and
      the other copies recorded as alternative origins on the surviving contig
  B1  interior background breaks, which set the N50
  B2  end shaving, which sets the contig count with little effect on N50

Only B1 is tuned per profile. The 500 bp repeat floor is fixed by read geometry
(2 x 250 bp reads, 450 bp inserts), not fitted.

Needs blastn on PATH and the closed reference FASTA. Accessions are in
data/benchmark_panel.csv; the sequences are not in this repository.

Run:  python3 scripts/09_fragment_model.py GENOME.fna --contigs 175 --n50 151653
"""

import argparse
import collections
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_REPEAT_BP = 500       # insert size; shorter repeats are spanned by a read pair
MIN_IDENTITY = 95.0
N50_TOLERANCE = 0.10      # fixed before the panel runs


def read_fasta(path):
    seqs, name, buf = {}, None, []
    with open(path) as handle:
        for line in handle:
            if line.startswith(">"):
                if name:
                    seqs[name] = "".join(buf)
                name, buf = line[1:].split()[0], []
            else:
                buf.append(line.strip())
    if name:
        seqs[name] = "".join(buf)
    return seqs


def self_hsps(path, min_identity=MIN_IDENTITY):
    with tempfile.TemporaryDirectory() as td:
        db = os.path.join(td, "db")
        subprocess.run(["makeblastdb", "-in", path, "-dbtype", "nucl", "-out", db],
                       capture_output=True, check=True)
        out = subprocess.run(
            ["blastn", "-query", path, "-db", db, "-task", "megablast",
             "-outfmt", "6 qseqid sseqid pident length qstart qend sstart send",
             "-evalue", "1e-30", "-perc_identity", str(min_identity),
             "-num_threads", "2", "-max_target_seqs", "10000", "-dust", "no"],
            capture_output=True, text=True, check=True).stdout
    hsps = []
    for line in out.splitlines():
        q, s, pid, alen, qs, qe, ss, se = line.split("\t")
        qs, qe, ss, se, alen = int(qs), int(qe), int(ss), int(se), int(alen)
        if q == s and abs(qs - ss) < 10 and abs(qe - se) < 10:
            continue                                     # the self-diagonal
        hsps.append((q, min(qs, qe), max(qs, qe), s, min(ss, se), max(ss, se), alen))
    return hsps


class DisjointSet:
    def __init__(self):
        self.parent = {}

    def find(self, x):
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


def repeat_families(hsps, min_len):
    """Merged repeat intervals per replicon, grouped into families."""
    per = collections.defaultdict(list)
    for q, qa, qb, s, sa, sb, alen in hsps:
        if alen >= min_len:
            per[q].append((qa, qb))
            per[s].append((sa, sb))
    merged = {}
    for sid, intervals in per.items():
        out = []
        for a, b in sorted(intervals):
            if out and a <= out[-1][1] + 1:
                out[-1][1] = max(out[-1][1], b)
            else:
                out.append([a, b])
        merged[sid] = [tuple(x) for x in out]
    index = {(sid, i): iv for sid, ivs in merged.items() for i, iv in enumerate(ivs)}

    def locate(sid, a, b):
        for i, (x, y) in enumerate(merged.get(sid, [])):
            if a <= y and x <= b:
                return (sid, i)
        return None

    dsu = DisjointSet()
    for key in index:
        dsu.find(key)
    for q, qa, qb, s, sa, sb, alen in hsps:
        if alen < min_len:
            continue
        kq, ks = locate(q, qa, qb), locate(s, sa, sb)
        if kq and ks:
            dsu.union(kq, ks)
    families = collections.defaultdict(list)
    for key in index:
        families[dsu.find(key)].append(key)
    return merged, index, families


def _contig(replicon, start, end, kind, alts=()):
    """alts are whole repeat-family-member intervals, taken as given.

    They are NOT offset-mapped onto this contig. repeat_families merges several
    HSP intervals into one span per replicon, and those HSPs need not be
    co-linear, so a position's offset in one member says nothing about its offset
    in another. In GCF_056382215.1 two 9.3 kb members of one family carry
    blaCTX-M-15 at offsets 1,705 and 6,754, which is 5 kb apart. An earlier
    version derived each alt's end from the representative's length and shifted
    alts on every cut, which placed that second copy outside its own family
    member's window and scored a gene that is plainly present as not recovered.

    So an alt says only: this contig came from a family whose members include
    that whole interval. Where in it, we do not know.
    """
    return dict(replicon=replicon, start=start, end=end,
                length=end - start + 1, kind=kind, alts=[tuple(a) for a in alts])


def _cut(c, offset):
    """Split a contig. Both halves keep the family's alt intervals whole.

    Narrowing them by offset would assume co-linearity between repeat copies,
    which does not hold (see _contig). Each half still came from that family, so
    each keeps the same unnarrowed windows.
    """
    left = dict(c, end=c["start"] + offset - 1, length=offset,
                alts=list(c["alts"]))
    right = dict(c, start=c["start"] + offset, length=c["length"] - offset,
                 alts=list(c["alts"]))
    return left, right


def component_a(seqs, hsps, min_repeat=MIN_REPEAT_BP):
    merged, index, families = repeat_families(hsps, min_repeat)
    root_of = {m: root for root, members in families.items() for m in members}
    keep_of = {root: max(members, key=lambda m: index[m][1] - index[m][0])
               for root, members in families.items()}
    contigs = []
    for sid, seq in seqs.items():
        pos, pieces = 1, []
        for i, (a, b) in enumerate(sorted(merged.get(sid, []))):
            if pos < a:
                pieces.append(("unique", pos, a - 1, None))
            pieces.append(("repeat", a, b, (sid, i)))
            pos = b + 1
        if pos <= len(seq):
            pieces.append(("unique", pos, len(seq), None))
        for kind, a, b, key in pieces:
            if b < a:
                continue
            if kind == "repeat":
                root = root_of[key]
                if keep_of[root] != key:
                    continue                      # collapsed into the representative
                alts = [(m[0], index[m][0], index[m][1])
                        for m in families[root] if m != key]
                contigs.append(_contig(sid, a, b, "repeat", alts))
            else:
                contigs.append(_contig(sid, a, b, "unique"))
    return contigs


def b1_interior(contigs, n_breaks, rng, min_piece=2000):
    out = [dict(c) for c in contigs]
    for _ in range(n_breaks):
        cand = [i for i, c in enumerate(out) if c["length"] >= 2 * min_piece]
        if not cand:
            break
        total = sum(out[i]["length"] for i in cand)
        target, acc = rng.random() * total, 0
        for i in cand:
            acc += out[i]["length"]
            if acc >= target:
                break
        left, right = _cut(out[i], rng.randint(min_piece, out[i]["length"] - min_piece))
        if out[i]["kind"] != "repeat":
            left["kind"] = right["kind"] = "background"
        out[i] = left
        out.append(right)
    return out


def load_tail_pool(path=None):
    """Real short-contig lengths that B2 draws from."""
    if path is None:
        path = os.path.join(HERE, os.pardir, "data", "medugu_tail_pool.txt")
    with open(path) as handle:
        return [int(line) for line in handle
                if line.strip() and not line.startswith("#")]


def b2_shave(contigs, target_n, rng, tail_pool, min_keep=2000):
    """End shaving with fragment lengths drawn from the real tail distribution.

    Drawing uniformly from 300 to 5000 bp, as an earlier version did, put four
    times too much sequence into the tail and made its contigs an order of
    magnitude too long: the deposits are 54.5 percent sub-500 bp contigs holding
    3.2 percent of the assembly.
    """
    out = [dict(c) for c in contigs]
    guard = 0
    while len(out) < target_n and guard < target_n * 80:
        guard += 1
        frag = rng.choice(tail_pool)
        big = [i for i, c in enumerate(out) if c["length"] >= frag + min_keep]
        if not big:
            continue
        i = rng.choice(big)
        if rng.random() < 0.5:
            left, right = _cut(out[i], frag)
            out[i], piece = right, left
        else:
            left, right = _cut(out[i], out[i]["length"] - frag)
            out[i], piece = left, right
        out.append(piece)
    return out


def fragment(seqs, hsps, n_interior, target_n, seed, min_repeat=MIN_REPEAT_BP,
             tail_pool=None):
    rng = random.Random(seed)
    if tail_pool is None:
        tail_pool = load_tail_pool()
    return b2_shave(b1_interior(component_a(seqs, hsps, min_repeat), n_interior, rng),
                    target_n, rng, tail_pool)


def n50(lengths):
    ordered = sorted(lengths, reverse=True)
    half, run = sum(ordered) / 2, 0
    for i, length in enumerate(ordered, 1):
        run += length
        if run >= half:
            return length, i
    return 0, 0


def fit(seqs, hsps, target_n, target_n50, seed, max_breaks=80, tail_pool=None,
        min_repeat=MIN_REPEAT_BP):
    """Search B1 for the N50 target, per seed. A is fixed; B2 follows the count."""
    if tail_pool is None:
        tail_pool = load_tail_pool()
    best = None
    for nb in range(max_breaks):
        contigs = fragment(seqs, hsps, nb, target_n, seed, min_repeat=min_repeat,
                           tail_pool=tail_pool)
        value, _ = n50([c["length"] for c in contigs])
        err = abs(value - target_n50) / target_n50
        if best is None or err < best[0]:
            best = (err, nb, contigs, value)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("genome")
    ap.add_argument("--contigs", type=int, required=True)
    ap.add_argument("--n50", type=int, required=True)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    seqs = read_fasta(args.genome)
    total = sum(len(s) for s in seqs.values())
    hsps = self_hsps(args.genome)
    print("genome: %d replicons, %s bp, %d HSPs" % (len(seqs), format(total, ","), len(hsps)))

    err, nb, contigs, value = fit(seqs, hsps, args.contigs, args.n50, args.seed)
    span = sum(c["length"] for c in contigs)
    _, l50 = n50([c["length"] for c in contigs])
    kinds = collections.Counter(c["kind"] for c in contigs)
    print("B1 breaks %d -> %d contigs, N50 %s (target %s, %.1f%% off), L50 %d"
          % (nb, len(contigs), format(value, ","), format(args.n50, ","), err * 100, l50))
    print("span %s bp, collapsed away %s bp (%.2f%%)"
          % (format(span, ","), format(total - span, ","), (total - span) / total * 100))
    print("contig kinds: %s" % dict(kinds))
    print("contigs carrying alternative origins: %d"
          % sum(1 for c in contigs if c["alts"]))
    short = [c["length"] for c in contigs if c["length"] < 10000]
    print("tail: %d contigs under 10 kb holding %.1f%% of the span"
          % (len(short), sum(short) / span * 100))
    if err > N50_TOLERANCE:
        print("WARNING: N50 is %.1f%% off target, outside the %.0f%% tolerance"
              % (err * 100, N50_TOLERANCE * 100))


if __name__ == "__main__":
    main()
