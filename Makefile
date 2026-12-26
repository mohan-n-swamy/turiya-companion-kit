.PHONY: start

start:
	@tmp=$$(mktemp -d); \
	trap 'rm -rf "$$tmp"' EXIT INT TERM; \
	HOME="$$tmp" PYTHONDONTWRITEBYTECODE=1 ./turiya tour </dev/null && \
	HOME="$$tmp" PYTHONDONTWRITEBYTECODE=1 ./turiya --dry-run --yes </dev/null && \
	HOME="$$tmp" PYTHONDONTWRITEBYTECODE=1 bash tests/selftest.sh && \
	HOME="$$tmp" PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v && \
	echo "Install for real: ./turiya (guided setup) or ./install.sh (skills)"
