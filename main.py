from config import DB_CONFIG, REPO_PATH
from db_setup import init_db
from semantic_memory import SemanticMemory
from engine_reconciler import HomeostaticEngine

def main():
    # 1. Resetear esquema y datos
    init_db()

    # 2. Prueba del módulo de memoria semántica
    memory = SemanticMemory(repo_path=REPO_PATH)
    rescued = memory.rescue_column_expression("models/marts.sql", "correction_delta")
    if rescued:
        print(f"-> Definición recuperada: {rescued}")

    # 3. Ejecutar reconciliación homeostática
    engine = HomeostaticEngine(db_config=DB_CONFIG)
    engine.run_reconciliation()

if __name__ == "__main__":
    main()