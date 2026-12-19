# Pre-submission conformity check

Checked against the Microbiology Society's "Prepare an article" guidance and the Article
types page, both read on 19 December 2026.

## Fixed in this pass

| item | what the journal asks | what was wrong | now |
|---|---|---|---|
| Section order | Abstract, **Data Summary, Impact Statement**, Introduction... | Impact Statement came before Data Summary | reordered |
| Declarations order | Conflicts, Funding, Ethics, Consent for publication, Author contributions | Author contributions came first, no ethics or consent sections | reordered, both sections added |
| Author contributions | CRediT taxonomy required | prose paragraph | rewritten in CRediT roles |
| Conflicts wording | "The author(s) declare that there are no conflicts of interest." | close paraphrase | journal's sentence used |
| Funding wording | if unfunded, "This work received no specific grant from any funding agency." | longer variant | journal's sentence used |
| Software in Methods | cite software with version and parameters | blastn versions, identity thresholds, seed and N50 tolerance had been moved to supplementary to save words; ART carried no version | restored inline; ART 2.5.8 recovered from the run log |

## Already conformant

- Single Word file, Times New Roman, continuous line numbering, page numbers.
- Title is a noun phrase with no colon; authors, affiliations and keywords on the title page.
- Keywords: six, within the three-to-six range.
- Abstract 268 words, no references, abbreviations defined. Impact Statement 150 words.
- Data Summary names the preregistration DOI, the code repository, the frozen tag, the
  BioProject accession and where panel and cohort accessions are listed.
- Results carry subheadings and state variability throughout.
- Tables 1 to 5 and Fig. 1 are each comprehensible without the text, with abbreviations
  and caveats defined in their legends.
- 28 references, all with DOIs, numbered in order of first appearance, none uncited.
- Main text about 7,020 words against the 3,000 to 7,000 range, which the Article types
  page states is "indicative, but not restrictive". Restoring the software parameters put
  it marginally over; that is the right trade, because the Methods requirement is explicit
  and the word count is not.

## Supplementary materials, assembled

Two files accompany the manuscript.

**Supplementary_tables_S1_S5.xlsx**

| sheet | contents |
|---|---|
| S1 | the 30 closed reference genomes of the calibration panel, with accession, strain, sequence type, country and collection year |
| S2 | all 52 assemblies of BioProject PRJNA952997, the 16 strict *K. pneumoniae* marked |
| S3 | the 40 unrelated deposits, with deposit, assembler, sequencing platform and N50 |
| S4 | the 26 machine-checked invariants, captured from a live run that passes all 26 |
| S5 | all 127 panel plasmid replicons with their representation in the MOB-suite reference database |

**Supplementary_deviation_record.md**, now carrying a new group E for the five analyses
added during revision, with the summary table extended to match.

S4 and S5 are new. S1's caption was corrected: it claimed 18 countries, one of which is a
literal missing value, so it now reads 17 named countries with one genome's country
unrecorded. Every supplementary reference in the manuscript now names a specific table
rather than pointing at "the supplementary material" in general.

## A gap found during this pass

The reference-database circularity analysis, which answers the referee's most consequential
point, existed only in a data file and had never been written into the manuscript. It is now
in Methods and Results, with the per-plasmid figures in Table S5. Had this been submitted as
it stood, the revision would not have addressed point 1 at all.

## Length, and a decision for you

The main text is about 7,285 words against the 3,000 to 7,000 range the Article types page
calls "indicative, but not restrictive". The overage is entirely referee-driven: a new method
arm with its table, the circularity analysis, clustered intervals, the multiplicity treatment,
and the software versions and parameters the journal's own replication requirement obliges us
to state in Methods. I have cut roughly 550 words of restatement across three passes to absorb it.

Getting under 7,000 from here means removing substance, not repetition. The two candidates
are the assignment-grading detail and the reference-support stratification, and moving either
wholesale to supplementary would weaken the answer to a referee point. My recommendation is
to submit at this length and say so in the response letter. Tell me if you would rather I cut.

## Still needed from you

1. **Corresponding author's email.** Required on the title page; currently absent.
2. **Author contributions.** The CRediT statement is my draft, not the true division of work.
3. **Author order, affiliations and department names.** Flagged on the title page; only the
   first author's department is known, the rest are assumed from institution.

## Judgement calls you may want to review

- **Ethics.** The study reanalyses public assemblies and generated no new human or animal
  material, so the section states that no approval or consent was sought. If your
  institution requires a formal exemption for secondary analysis of clinical-origin
  sequence data, that reference number should be added.
- **"Four- to fivefold" in the Impact Statement** sits alongside the exact 3.8 to 5.2 range
  in the body. Both are accurate and the referee offered either; change if you prefer one.
- **Figures at revision.** Fig. 1 is embedded. The journal wants separate files of at least
  300 dpi at revision, not at submission.
- **Supplementary material** is referenced in several places and must accompany the
  submission: panel and cohort accessions, the 26 self-check invariants, the deviation
  record, and the fragmentation and alignment parameter tables.
