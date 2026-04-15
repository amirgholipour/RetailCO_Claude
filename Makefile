.PHONY: infra generate ingest sap app run stop clean

infra:
	docker-compose up -d

generate:
	python data/generate_policies.py
	python data/generate_catalog.py
	python data/generate_orders.py
	python data/generate_ragas_testset.py

ingest:
	python -m app.ingestion.ingest_pdfs
	python -m app.ingestion.ingest_catalog

sap:
	uvicorn mock_sap.main:app --host 0.0.0.0 --port 8000 &

app:
	streamlit run app/main.py --server.port 8501

run: infra generate ingest sap app

stop:
	docker-compose down
	pkill -f "uvicorn mock_sap" || true

clean: stop
	docker-compose down -v
	rm -rf data/policies/*.pdf data/catalog.csv mock_sap/data/orders.json
