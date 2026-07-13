.PHONY: setup-backend setup-frontend dev

setup-backend:
	./scripts/setup-backend.sh

setup-frontend:
	./scripts/setup-frontend.sh

dev:
	./scripts/dev.sh
