import mysql.connector
from config import DB_CONFIG

class HomeostaticEngine:
    def __init__(self, db_config: dict):
        self.db_config = db_config

    def run_reconciliation(self):
        # 1. Actualización atómica simultánea de ERP y RAW
        multi_table_update = """
        UPDATE operational_pallets op
        JOIN raw_pallets rp ON op.pallet_id = rp.pallet_id
        JOIN physical_sensor_telemetry s ON op.pallet_id = s.pallet_id
        SET 
            op.units_declared = s.units_measured,
            op.status = 'AUTO_RECONCILED',
            op.updated_at = NOW(),
            rp.units = s.units_measured,
            rp.is_reconciled = TRUE,
            rp.ingested_at = NOW()
        WHERE rp.units != s.units_measured OR rp.is_reconciled = FALSE;
        """

        # 2. Propagación al Mart analítico
        upsert_mart = """
        INSERT INTO mart_pallet_production (pallet_id, line_id, units_final, correction_delta, reconciled_at)
        SELECT 
            r.pallet_id,
            r.line_id,
            s.units_measured,
            (s.units_measured - r.units) AS delta,
            NOW()
        FROM raw_pallets r
        JOIN physical_sensor_telemetry s ON r.pallet_id = s.pallet_id
        ON DUPLICATE KEY UPDATE 
            units_final = VALUES(units_final),
            correction_delta = VALUES(correction_delta),
            reconciled_at = NOW();
        """

        conn = mysql.connector.connect(**self.db_config)
        cursor = conn.cursor()
        
        # Ejecutamos primero la inserción al mart (calculando el delta antes del update)
        cursor.execute(upsert_mart)
        mart_rows = cursor.rowcount
        
        # Ejecutamos el update multi-tabla de sincronización
        cursor.execute(multi_table_update)
        updated_rows = cursor.rowcount
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f"[HomeostaticEngine MySQL] Sincronización completada. Filas afectadas: {updated_rows}, Mart upserts: {mart_rows}")