---
id: 11.11
title: Biology with Biopython
summary: Read DNA, find genes in it, and compare sequences.
before: strings (module 1), dictionaries (lesson 3.5) and files (lesson 4.3)
related: 1.6, 3.5, 4.3, 7.1, 8.13
source: GE014 | Biopython Tutorial and Cookbook | the Biopython contributors | Quick Start: What can you do with Biopython? | https://biopython.org/docs/latest/Tutorial/chapter_quick_start.html
---

## What it is and when to use it

DNA is a very long word with four letters: A, C, G and T. A gene is a piece of that word which says how to build a protein. Reading, cutting and comparing such words is just what a computer is good at.

**Biopython** knows the rules: which letters belong together, which three letters stand for which building block, and what the files of the great databases look like. You'd use it in a biology lab or for your studies.

## Set it up

```still "In your virtual environment"
python -m pip install biopython
```

You install `biopython`, but you write `from Bio import ...`. The examples run here.

## How it works

| Word | What it means |
|---|---|
| base | one letter: A, C, G or T |
| complement | the opposite strand: A with T, C with G |
| codon | three letters that stand for one amino acid |
| transcribe | from DNA to RNA: each T becomes a U |
| translate | from codons to a protein |
| FASTA | a text file with names and sequences |

DNA has two strands, and the second one is read in the other direction. That's why you often need the **reverse complement**: exchange each letter for its partner, and turn the whole thing round.

A gene begins with the start codon `ATG` and ends with a stop codon: `TAA`, `TAG` or `TGA`. In a protein, a stop is written as `*`.

## Examples

### A sequence

```python "Like a string, but it knows biology"
from Bio.Seq import Seq
from Bio.SeqUtils import gc_fraction

dna = Seq("ATGGCTTGTACCTGGAAATAA")

print(len(dna), dna[:3], dna.count("G"), dna.find("TGG"))
print("other strand:", dna.reverse_complement())
print("RNA:", dna.transcribe())
print("protein:", dna.translate(), "- up to the stop:", dna.translate(to_stop=True))
print(f"G and C: {gc_fraction(dna):.0%}")
```
```output
21 ATG 5 1
other strand: TTATTTCCAGGTACAAGCCAT
RNA: AUGGCUUGUACCUGGAAAUAA
protein: MACTWK* - up to the stop: MACTWK
G and C: 38%
```

A `Seq` can do nearly everything that a string can. The share of G and C is often used to compare species, and to choose a temperature in the lab.

### Read a file

```given genes.fasta "Three made-up genes"
>spot1 from the blue frog
ATGGCTTGTACCTGGAAAGATTGCTAA
>spot2 from the red frog
ATGGCTTGTACTTGGAAAGACTGCTAA
>tail from the red frog
ATGCCCCGTGGTTGA
```

```python "Every gene in a FASTA file"
from Bio import SeqIO

for record in SeqIO.parse("genes.fasta", "fasta"):
    print(f"{record.id:6} {len(record)} bases  {str(record.seq.translate(to_stop=True)):9} {record.description}")

long_ones = [record for record in SeqIO.parse("genes.fasta", "fasta") if len(record) > 20]
count = SeqIO.write(long_ones, "long.fasta", "fasta")
print(count, "written")
```
```output
spot1  27 bases  MACTWKDC  spot1 from the blue frog
spot2  27 bases  MACTWKDC  spot2 from the red frog
tail   15 bases  MPRG      tail from the red frog
2 written
```

`SeqIO` also knows other kinds of files, such as GenBank (`"genbank"`) and the output of sequencing machines (`"fastq"`). It gives you one record at a time, so a file of several GB is fine.

Did you see it? The two spot genes differ, but they make the same protein. Several codons stand for the same amino acid.

### Put two sequences next to each other

```python "What's the same?"
from Bio.Align import PairwiseAligner

aligner = PairwiseAligner(match_score=2, mismatch_score=-1, open_gap_score=-2, extend_gap_score=-0.5)
best = aligner.align("ATGGCTTGTACCTGG", "ATGGCTACCTAG")[0]
print("score:", best.score)
print(best)
```
```output
score: 18.0
target            0 ATGGCTTGTACCTGG 15
                  0 |||||---|||||.| 15
query             0 ATGGC---TACCTAG 12
```

A line means the same, a dot a difference, and a dash something that's missing in one of them. The program looks for the best way to lay them next to each other. It does that with dynamic programming ([[8.13|lesson 8.13]]). You decide how bad a difference is, and how bad a gap is.

### A realistic one: look for genes

Where in this piece of DNA could a gene be? It can be on both strands, and it can begin at the first, second or third letter. So there are six ways of reading.

```python "Open reading frames, in six directions"
import re

from Bio.Seq import Seq

def find_genes(dna, at_least=5):
    """Yields (strand, start, protein) for each ATG ... stop. The start counts from the left on that strand."""
    for strand, text in [("+", str(dna)), ("-", str(dna.reverse_complement()))]:
        for frame in range(3):
            codons = [text[i:i + 3] for i in range(frame, len(text) - 2, 3)]
            begin = None
            for number, codon in enumerate(codons):
                if codon == "ATG" and begin is None:
                    begin = number
                elif codon in ("TAA", "TAG", "TGA") and begin is not None:
                    protein = Seq("".join(codons[begin:number])).translate()
                    if len(protein) >= at_least:
                        yield strand, frame + 3 * begin, str(protein)
                    begin = None

dna = Seq("CCATGGCTTGTACCTGGAAAGATTAACGGCTTATTTGCATCGTTTACCCATGTTGGCATCC")
for strand, start, protein in find_genes(dna):
    print(f"{strand} strand, from {start}: {protein}")

print("cut with EcoRI at:", [m.start() for m in re.finditer("GAATTC", str(dna + "GAATTCGG"))])
```
```output
+ strand, from 2: MACTWKD
- strand, from 21: MQISR
- strand, from 10: MGKRCK
cut with EcoRI at: [61]
```

This only finds *candidates*. By chance, there's an `ATG` everywhere. Real genes are usually much longer, and in animals and plants they're cut into pieces, with other DNA in between. Regular expressions ([[7.1|lesson 7.1]]) are useful for finding short patterns, such as the place where an enzyme cuts.

## Common mistakes

### A capital makes a difference

`Seq("atg") == Seq("ATG")` is `False`, and `count("G")` misses the small ones. Databases use small letters for uncertain parts. Use `.upper()` if that doesn't matter to you.

### The wrong way round

`complement()` only exchanges the letters. The other strand is read backwards, so nearly always you want `reverse_complement()`.

### Counting from one

Biologists count from 1, and include the end. Python counts from 0, without the end. "Bases 10 to 20" in a paper is `dna[9:20]`.

### Asking a database too often

Biopython can also fetch sequences from the internet, with `Bio.Entrez`. The owners ask you to give your email address and not to send more than three requests per second. Save what you get in a file.

## Exercises

::: exercise count-codons "Which codon, how often?"
Write `codons(dna)`, which counts the codons, from the first letter on. It returns a dictionary, such as `{"ATG": 1, "GCT": 2}`. Letters that are left over at the end don't count. Small letters count as capitals.

```starter
def codons(dna):
    return {}

print(codons("ATGGCTGCTTA"))
```
hint: `range(0, len(dna) - 2, 3)` gives the beginnings.
```solution
from collections import Counter

def codons(dna):
    dna = str(dna).upper()
    return dict(Counter(dna[i:i + 3] for i in range(0, len(dna) - 2, 3)))

print(codons("ATGGCTGCTTA"))
```

```tests
# With letters left over
assert codons("ATGGCTGCTTA") == {"ATG": 1, "GCT": 2}, f"I got {codons('ATGGCTGCTTA')}."
# Exactly right
assert codons("ATGTAA") == {"ATG": 1, "TAA": 1}, f"I got {codons('ATGTAA')}."
# Small letters
assert codons("atgATG") == {"ATG": 2}
# Too short
assert codons("AT") == {} and codons("") == {}
# Only from the first letter on
assert codons("AATGAA") == {"AAT": 1, "GAA": 1}, "Only count from the first letter on, and not every group of three."
```
```wrong
def codons(dna):
    result = {}
    for i in range(0, len(dna) - 3, 3):
        codon = dna[i:i + 3].upper()
        result[codon] = result.get(codon, 0) + 1
    return result
```
:::

::: exercise both-strands "Look on both strands"
Write `find_both(dna, pattern)`. It returns a sorted list with the places where the pattern begins, on either of the two strands. Give all places as they are on the strand that you got, counted from 0. A pattern that's the same on both strands, such as `GAATTC`, is only given once for each place.

```starter
def find_both(dna, pattern):
    return [dna.find(pattern)]

print(find_both("CCATGAACATCC", "ATG"))
```
hint: On the other strand, you're looking for the reverse complement of the pattern. In the strand that you have, that's `CAT` for `ATG`.
hint: `text.translate(str.maketrans("ACGT", "TGCA"))[::-1]` is the reverse complement. A set removes the doubles.
```solution
def find_both(dna, pattern):
    other = pattern.translate(str.maketrans("ACGT", "TGCA"))[::-1]
    size = len(pattern)
    return [i for i in range(len(dna) - size + 1) if dna[i:i + size] in (pattern, other)]

print(find_both("CCATGAACATCC", "ATG"))
```

```tests
# One on each strand
assert find_both("CCATGAACATCC", "ATG") == [1, 2, 7], f"I got {find_both('CCATGAACATCC', 'ATG')}. There's CAT at 1 and at 7, and ATG at 2."
# The same on both strands
assert find_both("GGAATTCGAATTC", "GAATTC") == [1, 7], f"GAATTC is its own partner, so each place counts once. I got {find_both('GGAATTCGAATTC', 'GAATTC')}."
# Overlapping
assert find_both("AAAA", "AA") == [0, 1, 2], f"In AAAA, AA begins at 0, 1 and 2. I got {find_both('AAAA', 'AA')}."
assert find_both("AATT", "AA") == [0, 2]
# Nothing
assert find_both("CCCC", "ATG") == [] and find_both("A", "ATG") == []
```
```wrong
def find_both(dna, pattern):
    other = pattern.translate(str.maketrans("ACGT", "TGCA"))[::-1]
    places = []
    for wanted in (pattern, other):
        at = dna.find(wanted)
        while at >= 0:
            places.append(at)
            at = dna.find(wanted, at + len(wanted))
    return sorted(places)
```
:::

## Where to go next

- The [Biopython tutorial](https://biopython.org/docs/latest/Tutorial/) is long and good. It continues with databases, evolutionary trees and the 3D shape of proteins.
- [Rosalind](https://rosalind.info/) has hundreds of small exercises, from counting letters up to real research.
- For large tables of measurements, you use pandas ([[9.4|lesson 9.4]]).
