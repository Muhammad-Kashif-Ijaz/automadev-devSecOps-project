.PHONY: launch launch-fast health test backend-test compose-up compose-down scan docker-build

test: backend-test

launch:
	./scripts/automadev-up.sh

launch-fast:
	SKIP_BUILD=true ./scripts/automadev-up.sh

health:
	./scripts/healthcheck.sh

backend-test:
	cd backend && python -m unittest discover -s tests -p "test_*.py"

compose-up:
	docker compose up --build

compose-down:
	docker compose down

scan:
	cd backend && python -m app.services.guardian_cli --workspace ..

docker-build:
	docker build -t automadev-backend:local backend
	docker build -t automadev-frontend:local frontend
