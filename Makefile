BIN=.venv/bin
.PHONY: install check serve build e2e
install:
	python3 -m venv .venv
	$(BIN)/python -m pip install -r backend/requirements.txt
	cd frontend && npm ci
build:
	cd frontend && npm run build
serve:
	$(BIN)/uvicorn backend.main:app --port 4200 --no-proxy-headers --no-access-log
check:
	$(BIN)/ruff check backend tests sample-data
	$(BIN)/ruff format --check backend tests sample-data
	$(BIN)/pytest -q
	cd frontend && npm run lint && npm test -- --watch=false
	$(MAKE) build
e2e:
	$(BIN)/python tests/e2e.py
	$(BIN)/python tests/schema_browser.py
	$(BIN)/python tests/paging_browser.py

.PHONY: migrate auth-e2e
migrate:
	$(BIN)/alembic -c backend/alembic.ini upgrade head
auth-e2e:
	$(BIN)/python tests/account_browser.py

.PHONY: recovery
recovery:
	PYTHONPATH=. $(BIN)/python tests/recovery.py

.PHONY: proxy-smoke
proxy-smoke:
	$(BIN)/python tests/proxy_smoke.py

.PHONY: docker-smoke
docker-smoke:
	bash tests/docker_smoke.sh $(IMAGE)

.PHONY: accessibility
accessibility:
	$(BIN)/python tests/accessibility_browser.py

.PHONY: docker-account-smoke
docker-account-smoke:
	$(BIN)/python tests/docker_account_smoke.py "$(or $(IMAGE),datalens-phase3-local)"
