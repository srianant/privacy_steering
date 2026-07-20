# Build targets for the two parallel outputs of the same content source
# (main.tex). `make preprint` is the existing arxiv-style build, unchanged;
# `make acl` generates acl/main_acl.tex from main.tex via acl/build_acl.py
# (ACL ARR two-column review-mode format) and builds it.

.PHONY: preprint acl clean

preprint:
	pdflatex main && bibtex main && pdflatex main && pdflatex main

acl:
	cd acl && python3 build_acl.py \
	  && pdflatex main_acl && bibtex main_acl \
	  && pdflatex main_acl && pdflatex main_acl

clean:
	rm -f main.aux main.bbl main.blg main.log main.out
	rm -f acl/main_acl.aux acl/main_acl.bbl acl/main_acl.blg acl/main_acl.log acl/main_acl.out
