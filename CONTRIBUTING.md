# Contributing to MBPDB

The Milk Bioactive Peptide Database is a community resource. It is only as good as the records in
it, so contributions of data matter as much as contributions of code. Corrections are especially
welcome: if a record is wrong, telling us is a contribution.

By participating you agree to abide by the [Code of Conduct](CODE_OF_CONDUCT.md).

## Contributing data

This is the most valuable thing most people can do.

**To propose new bioactive peptides or new parent proteins**, email
**Contact-MBPDB@oregonstate.edu**. Include for each peptide:

- the peptide sequence, in single-letter amino-acid code
- the parent protein and the species it came from
- the reported bioactive function
- the potency and the units, where it was measured, and the assay used
- the citation for the primary source, ideally with a DOI or PMID

Curation is manual. We check each proposed record against the primary source before it enters the
database, so a precise citation speeds this up considerably.

**To report an incorrect record**, open an issue or email the address above. Say which record,
what is wrong, and what the primary source actually reports. Records that cannot be traced to an
experimental source are removed.

**Please do not submit** peptides whose only support is a prediction. MBPDB records peptides with
reported experimental bioactivity; predicted-only entries would make the database unusable as a
reference set.

## Reporting a problem with the site

Open an issue describing what you did, what you expected and what happened. For search problems,
include the sequence or query you used and whether you were using exact or homology search.
Screenshots help.

For a security vulnerability, do not open a public issue. Use GitHub's private vulnerability
reporting on this repository, or email the address above.

## Contributing code

1. Fork the repository and create a branch from the default branch.
2. Keep each pull request to one logical change.
3. Describe what the change does and why, and link any issue it closes.
4. A maintainer will review it. Expect a first response within **five working days**.
5. Reviews are about the code. Questions and requested changes are the normal path to merge.

Changes that affect search behaviour, homology scoring or how records are matched need particular
care: published analyses have been run against this database, and a change in matching can change
somebody's results. Say in the pull request what the change does to search output, and include a
before-and-after on a small example where you can.

## Database records and code are separate

The source code and the database records are different things and may be covered by different
terms. If you are reusing MBPDB, check both. For questions about reusing the records themselves,
email **Contact-MBPDB@oregonstate.edu**.

## Credit

Contributors of data are credited in the database documentation. Substantial data contributions
are acknowledged in publications describing database updates.
