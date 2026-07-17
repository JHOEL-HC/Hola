import pymysql
import sys

# Credenciales
DB_CONFIG = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': '2486',
    'database': 'honoris_school'
}

def test_connection():
    try:
        # Conectar
        connection = pymysql.connect(**DB_CONFIG)
        print("✅ Conexión exitosa a MariaDB")
        
        cursor = connection.cursor()
        
        # Obtener lista de tablas
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"\n📋 Tablas encontradas ({len(tables)}):")
        for table in tables:
            print(f"  - {table[0]}")
        
        # Obtener estructura de cada tabla
        print("\n" + "="*80)
        print("📊 ESTRUCTURA DE LAS TABLAS")
        print("="*80)
        
        for table in tables:
            table_name = table[0]
            print(f"\n🔹 Tabla: {table_name}")
            cursor.execute(f"DESCRIBE {table_name}")
            columns = cursor.fetchall()
            
            print(f"{'Campo':<30} {'Tipo':<20} {'Null':<6} {'Key':<6} {'Default':<10}")
            print("-" * 80)
            for col in columns:
                field, type_, null, key, default, extra = col
                print(f"{field:<30} {type_:<20} {null:<6} {key:<6} {str(default):<10}")
            
            # Contar registros
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"\n📊 Registros existentes: {count}")
        
        cursor.close()
        connection.close()
        print("\n✅ Verificación completada")
        
    except pymysql.Error as e:
        print(f"❌ Error de conexión: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_connection()
