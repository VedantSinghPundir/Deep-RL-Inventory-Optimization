# Final IEEE Paper

This directory contains the authoritative six-page IEEE conference paper and its supporting post-hoc analysis.

- `main.tex` is the manuscript source.
- `references.bib` contains the verified bibliography.
- `figures/` contains the experimental figures used by the paper.
- `MECE-689_Vedant_Singh_Pundir_Project_Report.pdf` is the compiled submission copy.
- `posthoc_analysis.py` reproduces the crossed-bootstrap uncertainty analysis from frozen final CSVs.
- `posthoc_two_way_uncertainty.csv` contains the machine-readable post-hoc results.
- `POSTHOC_ANALYSIS.md` documents the method, limitations, and reported intervals.

From this directory, compile with:

```bash
tectonic main.tex --keep-logs --keep-intermediates
```

Alternatively, use PDFLaTeX and BibTeX (`pdflatex`, `bibtex`, `pdflatex`, `pdflatex`). The output must contain exactly six pages including references.

From the repository root, reproduce the post-hoc statistics with:

```bash
python paper/posthoc_analysis.py
```

The analysis reads existing frozen result files only. It does not train or evaluate a policy.

