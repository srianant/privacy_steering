# Build targets for the paper.
#
#   make preprint  arxiv-style build of main.tex           -> main.pdf
#   make judge     JUDGe 2026 (NeurIPS workshop) build      -> judge/main_judge.pdf
#   make acl       ACL ARR review build, generated from main.tex
#                                                           -> acl/main_acl.pdf
#
# `make judge` is the PRIMARY target (advisor 2026-07-26: JUDGe is the sole
# submission target, deadline Aug 29). `make acl` is FROZEN — the ARR path is
# deferred, the target is retained but not developed; see acl/README.md and
# the header of acl/build_acl.py.
#
# Numerics shared by the judge and acl builds live in values.py; `make values`
# runs its drift check on its own.

.PHONY: preprint judge acl values clean

preprint:
	pdflatex main && bibtex main && pdflatex main && pdflatex main

judge:
	cd judge && python3 build_judge.py \
	  && pdflatex main_judge && bibtex main_judge \
	  && pdflatex main_judge && pdflatex main_judge

acl:
	cd acl && python3 build_acl.py \
	  && pdflatex main_acl && bibtex main_acl \
	  && pdflatex main_acl && pdflatex main_acl

values:
	python3 values.py --check

clean:
	rm -f main.aux main.bbl main.blg main.log main.out
	rm -f acl/main_acl.aux acl/main_acl.bbl acl/main_acl.blg acl/main_acl.log acl/main_acl.out
	rm -f judge/main_judge.aux judge/main_judge.bbl judge/main_judge.blg judge/main_judge.log judge/main_judge.out
