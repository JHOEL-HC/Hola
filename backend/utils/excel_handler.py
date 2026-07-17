import pandas as pd
from typing import List, Dict
from datetime import datetime
import io

class ExcelHandler:
    
    @staticmethod
    def leer_estudiantes_excel(file_content: bytes) -> List[Dict]:
        """
        Leer archivo Excel con estudiantes
        Columnas esperadas: DNI, Nombres, Apellidos, Fecha Nacimiento, Correo Institucional, Grado, Sección
        """
        try:
            df = pd.read_excel(io.BytesIO(file_content))
            
            # Normalizar nombres de columnas
            df.columns = df.columns.str.strip().str.lower()
            
            # Validar columnas requeridas
            columnas_requeridas = ['dni', 'nombres', 'apellidos', 'fecha_nacimiento', 'grado', 'seccion']
            columnas_faltantes = [col for col in columnas_requeridas if col not in df.columns]
            
            if columnas_faltantes:
                raise ValueError(f"Faltan columnas requeridas: {', '.join(columnas_faltantes)}")
            
            # Convertir a lista de diccionarios
            estudiantes = []
            for idx, row in df.iterrows():
                try:
                    estudiante = {
                        'dni': str(row['dni']).strip(),
                        'nombres': str(row['nombres']).strip(),
                        'apellidos': str(row['apellidos']).strip(),
                        'fecha_nacimiento': pd.to_datetime(row['fecha_nacimiento']).date(),
                        'correo_institucional': str(row.get('correo_institucional', '')).strip() or None,
                        'numero_grado': int(row['grado']),
                        'letra_seccion': str(row['seccion']).strip().upper(),
                        'fila': idx + 2  # +2 porque pandas empieza en 0 y hay encabezado
                    }
                    estudiantes.append(estudiante)
                except Exception as e:
                    estudiantes.append({
                        'error': f"Fila {idx + 2}: {str(e)}",
                        'fila': idx + 2
                    })
            
            return estudiantes
        
        except Exception as e:
            raise ValueError(f"Error al leer archivo Excel: {str(e)}")
    
    @staticmethod
    def crear_plantilla_estudiantes() -> bytes:
        """
        Crear plantilla Excel para importación de estudiantes
        """
        df = pd.DataFrame({
            'DNI': ['12345678', '87654321'],
            'Nombres': ['Juan Carlos', 'María Elena'],
            'Apellidos': ['Pérez García', 'González López'],
            'Fecha_Nacimiento': ['2010-03-15', '2010-07-22'],
            'Correo_Institucional': ['juan.perez@honoris.edu', 'maria.gonzalez@honoris.edu'],
            'Grado': [1, 1],
            'Seccion': ['A', 'B']
        })
        
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Estudiantes')
        
        output.seek(0)
        return output.getvalue()
    
    @staticmethod
    def exportar_a_excel(data: List[Dict], nombre_hoja: str = 'Datos') -> bytes:
        """
        Exportar datos a Excel
        """
        df = pd.DataFrame(data)
        
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name=nombre_hoja)
        
        output.seek(0)
        return output.getvalue()
    
    @staticmethod
    def exportar_a_csv(data: List[Dict]) -> str:
        """
        Exportar datos a CSV
        """
        df = pd.DataFrame(data)
        return df.to_csv(index=False)