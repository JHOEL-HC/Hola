import re
from typing import Optional
from datetime import date

class Validators:
    
    @staticmethod
    def validar_dni(dni: str) -> tuple[bool, Optional[str]]:
        """
        Validar formato de DNI
        Retorna (es_valido, mensaje_error)
        """
        if not dni:
            return False, "DNI es requerido"
        
        if not dni.isdigit():
            return False, "DNI debe contener solo números"
        
        if len(dni) != 8:
            return False, "DNI debe tener exactamente 8 dígitos"
        
        return True, None
    
    @staticmethod
    def validar_email(email: str) -> tuple[bool, Optional[str]]:
        """
        Validar formato de email
        """
        if not email:
            return True, None  # Email es opcional
        
        patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(patron, email):
            return False, "Formato de email inválido"
        
        return True, None
    
    @staticmethod
    def validar_fecha_nacimiento(fecha: date) -> tuple[bool, Optional[str]]:
        """
        Validar que la fecha de nacimiento sea razonable
        """
        if not fecha:
            return False, "Fecha de nacimiento es requerida"
        
        hoy = date.today()
        edad = hoy.year - fecha.year - ((hoy.month, hoy.day) < (fecha.month, fecha.day))
        
        if edad < 3 or edad > 25:
            return False, "La edad debe estar entre 3 y 25 años para un estudiante"
        
        return True, None
    
    @staticmethod
    def validar_password(password: str, confirmar: Optional[str] = None) -> tuple[bool, Optional[str]]:
        """
        Validar contraseña
        """
        if not password:
            return False, "Contraseña es requerida"
        
        if len(password) < 6:
            return False, "La contraseña debe tener al menos 6 caracteres"
        
        if confirmar is not None and password != confirmar:
            return False, "Las contraseñas no coinciden"
        
        return True, None