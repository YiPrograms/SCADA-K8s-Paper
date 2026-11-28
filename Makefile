JOB := main
PDFLATEX ?= pdflatex
BIBTEX ?= bibtex
PYTHON ?= python3
TEXFLAGS := -interaction=nonstopmode -halt-on-error -file-line-error -recorder
OVERLEAF_GIT_URL ?= https://git@git.overleaf.com/6b0ab4dfc63ce502d846c1f8

.PHONY: all figures source sync-overleaf clean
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

sync-overleaf:
	@set -e; \
	if [ -f .env ]; then set -a; . ./.env; set +a; fi; \
	SYNC_DIR=$$(mktemp -d /tmp/overleaf-sync.XXXXXX); \
	trap 'rm -rf "$$SYNC_DIR"' EXIT; \
	REV=$$(git rev-parse --short HEAD 2>/dev/null || echo "local"); \
	git_ol() { \
		if [ -n "$$OVERLEAF_TOKEN" ]; then \
			GIT_TERMINAL_PROMPT=0 git -c credential.helper='!f() { echo "username=git"; echo "password=$$OVERLEAF_TOKEN"; }; f' "$$@"; \
		else \
			git "$$@"; \
		fi; \
	}; \
	git_ol clone "$(OVERLEAF_GIT_URL)" "$$SYNC_DIR"; \
	cp $(JOB).tex references.bib "$$SYNC_DIR/"; \
	for f in IEEEtran.cls IEEEtran.bst; do \
		if ! diff -q --strip-trailing-cr "$$f" "$$SYNC_DIR/$$f" >/dev/null 2>&1; then \
			cp "$$f" "$$SYNC_DIR/$$f"; \
		fi; \
	done; \
	mkdir -p "$$SYNC_DIR/figures"; \
	rm -f "$$SYNC_DIR/figures/"*.pdf; \
	cp figures/*.pdf "$$SYNC_DIR/figures/"; \
	cd "$$SYNC_DIR"; \
	if [ -n "$$(git status --porcelain)" ]; then \
		git add $(JOB).tex references.bib IEEEtran.cls IEEEtran.bst figures/; \
		git commit -m "Sync from SCADA-K8s-Paper ($$REV)"; \
		git_ol push origin HEAD; \
	else \
		echo "Overleaf is already up to date."; \
	fi

clean:
	rm -f $(JOB).aux $(JOB).bbl $(JOB).blg $(JOB).log $(JOB).out $(JOB).fls $(JOB).synctex.gz
