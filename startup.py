"""RetailCo Startup Orchestrator — Boots all services and launches the app."""
import os
import sys
import time
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
POLICIES_DIR = DATA_DIR / "policies"
CATALOG_PATH = DATA_DIR / "catalog.csv"
ORDERS_PATH = ROOT / "mock_sap" / "data" / "orders.json"
TESTSET_PATH = DATA_DIR / "ragas_testset.json"
ENV_PATH = ROOT / ".env"
ENV_EXAMPLE_PATH = ROOT / ".env.example"


def print_step(step: int, msg: str):
    """Print a formatted step message."""
    print(f"\n{'='*60}")
    print(f"  Step {step}: {msg}")
    print(f"{'='*60}")


def check_env():
    """Ensure .env file exists with required keys."""
    if ENV_PATH.exists():
        print("[OK] .env file found.")
        return True

    if ENV_EXAMPLE_PATH.exists():
        shutil.copy(ENV_EXAMPLE_PATH, ENV_PATH)
        print("[CREATED] Copied .env.example -> .env")
        print("[ACTION REQUIRED] Please add your GOOGLE_API_KEY to the .env file and re-run this script.")
        sys.exit(1)
    else:
        print("[ERROR] No .env or .env.example found.")
        print("  Create a .env file with at minimum:")
        print("    GOOGLE_API_KEY=your-key-here")
        sys.exit(1)


def start_docker_services():
    """Start Docker Compose services."""
    print_step(1, "Starting Docker services (Qdrant, Redis, Langfuse)")
    try:
        subprocess.run(
            ["docker-compose", "up", "-d"],
            cwd=str(ROOT),
            check=True,
        )
        print("[OK] Docker services started.")
    except FileNotFoundError:
        try:
            subprocess.run(
                ["docker", "compose", "up", "-d"],
                cwd=str(ROOT),
                check=True,
            )
            print("[OK] Docker services started (docker compose v2).")
        except FileNotFoundError:
            print("[WARNING] Docker not found. Ensure Qdrant, Redis, and Langfuse are running manually.")
        except subprocess.CalledProcessError as e:
            print(f"[WARNING] Docker compose failed: {e}")
    except subprocess.CalledProcessError as e:
        print(f"[WARNING] Docker compose failed: {e}")


def wait_for_services():
    """Wait for services to become ready."""
    print_step(2, "Waiting for services to initialize")
    for i in range(10, 0, -1):
        print(f"  Waiting... {i}s remaining", end="\r")
        time.sleep(1)
    print("  Services should be ready.         ")
    print("[OK] Wait complete.")


def generate_data():
    """Generate synthetic data if it does not already exist."""
    print_step(3, "Checking / generating synthetic data")

    # Check which data needs generating
    has_policies = POLICIES_DIR.exists() and any(POLICIES_DIR.glob("*.pdf"))
    has_catalog = CATALOG_PATH.exists()
    has_orders = ORDERS_PATH.exists()
    has_testset = TESTSET_PATH.exists()

    if has_policies and has_catalog and has_orders and has_testset:
        print("[OK] All data files already exist. Skipping generation.")
        return

    if not has_policies:
        print("  Generating policy PDFs...")
        subprocess.run([sys.executable, str(DATA_DIR / "generate_policies.py")], cwd=str(ROOT), check=False)

    if not has_catalog:
        print("  Generating product catalog...")
        subprocess.run([sys.executable, str(DATA_DIR / "generate_catalog.py")], cwd=str(ROOT), check=False)

    if not has_orders:
        print("  Generating order data...")
        subprocess.run([sys.executable, str(DATA_DIR / "generate_orders.py")], cwd=str(ROOT), check=False)

    if not has_testset:
        print("  Generating RAGAS test set...")
        subprocess.run([sys.executable, str(DATA_DIR / "generate_ragas_testset.py")], cwd=str(ROOT), check=False)

    print("[OK] Data generation complete.")


def download_spacy_model():
    """Download spaCy NER model for Presidio PII detection."""
    print_step(4, "Downloading spaCy model (en_core_web_lg)")
    subprocess.run(
        [sys.executable, "-m", "spacy", "download", "en_core_web_lg"],
        cwd=str(ROOT),
        check=False,
    )
    print("[OK] spaCy model ready.")


def ingest_data():
    """Ingest documents into Qdrant vector store."""
    print_step(5, "Ingesting data into Qdrant")

    print("  Ingesting policy PDFs...")
    result = subprocess.run(
        [sys.executable, "-m", "app.ingestion.ingest_pdfs"],
        cwd=str(ROOT),
        check=False,
    )
    if result.returncode == 0:
        print("  [OK] Policy PDFs ingested.")
    else:
        print("  [WARNING] Policy PDF ingestion had issues (may already be ingested).")

    print("  Ingesting product catalog...")
    result = subprocess.run(
        [sys.executable, "-m", "app.ingestion.ingest_catalog"],
        cwd=str(ROOT),
        check=False,
    )
    if result.returncode == 0:
        print("  [OK] Product catalog ingested.")
    else:
        print("  [WARNING] Catalog ingestion had issues (may already be ingested).")


def start_mock_sap():
    """Start the mock SAP API server in the background."""
    print_step(6, "Starting Mock SAP API (port 8008)")
    try:
        process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "mock_sap.main:app", "--port", "8008"],
            cwd=str(ROOT),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print(f"[OK] Mock SAP API started (PID: {process.pid}).")
        return process
    except Exception as e:
        print(f"[WARNING] Could not start Mock SAP API: {e}")
        return None


def launch_streamlit():
    """Launch the Streamlit application."""
    print_step(7, "Launching Streamlit app (port 8505)")
    print()
    print("=" * 60)
    print("  RetailCo AI Support Agent is starting!")
    print()
    print("  App:      http://localhost:8505")
    print("  Langfuse: http://localhost:3003")
    print("  SAP API:  http://localhost:8008/docs")
    print("=" * 60)
    print()

    try:
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", "app/main.py", "--server.port", "8505"],
            cwd=str(ROOT),
            check=True,
        )
    except KeyboardInterrupt:
        print("\n[INFO] Shutting down...")
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Streamlit failed to start: {e}")
        sys.exit(1)


def main():
    """Run the full startup sequence."""
    print()
    print("=" * 60)
    print("  RetailCo AI Support Agent — Startup Orchestrator")
    print("=" * 60)

    # Step 0: Check environment
    check_env()

    # Step 1: Docker services
    start_docker_services()

    # Step 2: Wait for services
    wait_for_services()

    # Step 3: Generate data
    generate_data()

    # Step 4: spaCy model
    download_spacy_model()

    # Step 5: Ingest into Qdrant
    ingest_data()

    # Step 6: Mock SAP API
    sap_process = start_mock_sap()

    # Step 7: Launch Streamlit
    try:
        launch_streamlit()
    finally:
        if sap_process:
            print("[INFO] Stopping Mock SAP API...")
            sap_process.terminate()
            sap_process.wait(timeout=5)


if __name__ == "__main__":
    main()
