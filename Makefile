# Entry points for working on the site. `make` on its own lists them.
#
# Keep the Hugo version here in sync with HUGO_VERSION in
# .github/workflows/deploy.yml so local builds match CI.
HUGO_VERSION := 0.165.0

.DEFAULT_GOAL := help

.PHONY: help serve build check new-project clean version

help: ## Show this help
	@grep -hE '^[a-z-]+:.*?## ' $(MAKEFILE_LIST) | \
		awk -F':.*?## ' '{printf "  \033[1m%-14s\033[0m %s\n", $$1, $$2}'

serve: ## Live-reloading preview at http://localhost:1313/ (includes drafts)
	hugo server --buildDrafts --navigateToChanged

build: ## Production build into public/ (excludes drafts)
	hugo --gc --minify

check: build ## Build, then fail if any internal link is broken
	python3 scripts/check_links.py public

new-project: ## Create a project: make new-project SLUG=my-thing
	@test -n "$(SLUG)" || { echo "usage: make new-project SLUG=my-thing"; exit 1; }
	hugo new content projects/$(SLUG).md
	@echo "Created content/projects/$(SLUG).md - it is a draft until you set draft: false"

clean: ## Remove build output and caches
	rm -rf public resources .hugo_build.lock

version: ## Show the local Hugo version (should match CI)
	@hugo version
	@echo "CI pins: $(HUGO_VERSION)"
