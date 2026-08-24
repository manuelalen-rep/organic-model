import mysql.connector
from config import DB_CONFIG

DDL_STATEMENTS = [
    "DROP TABLE IF EXISTS mart_pallet_production;",
    "DROP TABLE IF EXISTS raw_pallets;",
    "DROP TABLE IF EXISTS physical_sensor_telemetry;",
    "DROP TABLE IF EXISTS operational_pallets;",

    """
    CREATE TABLE operational_pallets (
        pallet_id VARCHAR(50) PRIMARY KEY,
        line_id VARCHAR(20),
        units_declared INT,
        status VARCHAR(20),
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
    ) ENGINE=InnoDB;
    """,
    """
    CREATE TABLE physical_sensor_telemetry (
        event_id VARCHAR(50) PRIMARY KEY,
        pallet_id VARCHAR(50),
        line_id VARCHAR(20),
        units_measured INT,
        sensor_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB;
    """,
    """
    CREATE TABLE raw_pallets (
        pallet_id VARCHAR(50) PRIMARY KEY,
        line_id VARCHAR(20),
        units INT,
        is_reconciled BOOLEAN DEFAULT FALSE,
        ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
    ) ENGINE=InnoDB;
    """,
    """
    CREATE TABLE mart_pallet_production (
        pallet_id VARCHAR(50) PRIMARY KEY,
        line_id VARCHAR(20),
        units_final INT,
        correction_delta INT,
        reconciled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
    ) ENGINE=InnoDB;
    """
]

DATA_INSERTS = """
-- 1. Origen Operacional (ERP)
INSERT INTO operational_pallets (pallet_id, line_id, units_declared, status, updated_at) VALUES
    ('PAL-201', 'L1', 120, 'OPEN', NOW() - INTERVAL 2 HOUR),
    ('PAL-202', 'L1', 80,  'OPEN', NOW() - INTERVAL 2 HOUR),
    ('PAL-203', 'L2', 150, 'OPEN', NOW() - INTERVAL 1 HOUR),
    ('PAL-204', 'L2', 200, 'OPEN', NOW() - INTERVAL 30 MINUTE),
    ('PAL-205', 'L3', 95,  'OPEN', NOW() - INTERVAL 10 MINUTE);

-- 2. Capa RAW
INSERT INTO raw_pallets (pallet_id, line_id, units, is_reconciled, ingested_at) VALUES
    ('PAL-201', 'L1', 120, FALSE, NOW() - INTERVAL 2 HOUR),
    ('PAL-202', 'L1', 80,  FALSE, NOW() - INTERVAL 2 HOUR),
    ('PAL-203', 'L2', 150, FALSE, NOW() - INTERVAL 1 HOUR),
    ('PAL-204', 'L2', 200, FALSE, NOW() - INTERVAL 30 MINUTE),
    ('PAL-205', 'L3', 95,  FALSE, NOW() - INTERVAL 10 MINUTE);

-- 3. Telemetría Real
INSERT INTO physical_sensor_telemetry (event_id, pallet_id, line_id, units_measured, sensor_timestamp) VALUES
    ('EV-101', 'PAL-201', 'L1', 114, NOW() - INTERVAL 110 MINUTE),
    ('EV-102', 'PAL-202', 'L1', 88,  NOW() - INTERVAL 105 MINUTE),
    ('EV-103', 'PAL-203', 'L2', 150, NOW() - INTERVAL 55 MINUTE),
    ('EV-104', 'PAL-204', 'L2', 173, NOW() - INTERVAL 20 MINUTE);
"""

def init_db():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    for stmt in DDL_STATEMENTS:
        cursor.execute(stmt)
    for stmt in DATA_INSERTS.split(";"):
        stmt_clean = stmt.strip()
        if stmt_clean:
            cursor.execute(stmt_clean)
    conn.commit()
    cursor.close()
    conn.close()
    print("[DB Setup MySQL] Esquemas y datos de prueba creados.")

if __name__ == "__main__":
    init_db()