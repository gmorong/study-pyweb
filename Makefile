.PHONY: build prepare serve
prepare:
	python experiment.py
	curl --fail --silent --show-error --location https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-svg.js --output docs/generated/tex-svg.js
	printf '%s\n' 'd4295dc33744836935c1399feece5159577b34c5c8ffb9f1c6324cd82e03a882  docs/generated/tex-svg.js' | shasum -a 256 -c -
build: prepare
	mkdocs build --strict
serve: prepare
	mkdocs serve
