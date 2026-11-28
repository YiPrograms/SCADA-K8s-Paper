JOB := main
PDFLATEX ?= pdflatex
BIBTEX ?= bibtex
PYTHON ?= python3
TEXFLAGS := -interaction=nonstopmode -halt-on-error -file-line-error -recorder

.PHONY: all figures source clean
all: $(JOB).pdf

$(JOB).pdf: $(JOB).tex references.bib IEEEtran.cls IEEEtran.bst $(wildcard figures/*.pdf)
	$(PDFLATEX) $(TEXFLAGS) $(JOB).tex
	$(BIBTEX) $(JOB)
	$(PDFLATEX) $(TEXFLAGS) $(JOB).tex
	$(PDFLATEX) $(TEXFLAGS) $(JOB).tex

figures:
	$(PYTHON) figure_sources/generate_diagrams.py
	$(PYTHON) figure_sources/generate_plots.py

source: all
	rm -f ../Submission.zip
	zip -r ../Submission.zip $(JOB).tex references.bib IEEEtran.cls IEEEtran.bst Makefile README.md .gitignore figures figure_sources -x '*/__pycache__/*'

clean:
	rm -f $(JOB).aux $(JOB).bbl $(JOB).blg $(JOB).log $(JOB).out $(JOB).fls $(JOB).synctex.gz
