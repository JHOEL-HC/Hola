-- Tabla de usuarios para autenticación
CREATE TABLE IF NOT EXISTS `usuario` (
  `id_usuario` INT(11) NOT NULL AUTO_INCREMENT,
  `username` VARCHAR(100) NOT NULL UNIQUE,
  `password_hash` VARCHAR(255) NOT NULL,
  `rol` ENUM('administrador', 'docente', 'estudiante') NOT NULL,
  `id_referencia` INT(11) NULL COMMENT 'ID del docente o estudiante según el rol',
  `activo` TINYINT(1) NOT NULL DEFAULT 1,
  `fecha_creacion` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  `ultimo_acceso` TIMESTAMP NULL,
  PRIMARY KEY (`id_usuario`),
  KEY `idx_username` (`username`),
  KEY `idx_rol` (`rol`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Tabla de auditoría
CREATE TABLE IF NOT EXISTS `auditoria` (
  `id_auditoria` INT(11) NOT NULL AUTO_INCREMENT,
  `id_usuario` INT(11) NOT NULL,
  `accion` VARCHAR(255) NOT NULL,
  `tabla_afectada` VARCHAR(100) NULL,
  `id_registro` INT(11) NULL,
  `detalles` TEXT NULL,
  `ip_address` VARCHAR(50) NULL,
  `fecha_hora` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_auditoria`),
  KEY `idx_usuario` (`id_usuario`),
  KEY `idx_fecha` (`fecha_hora`),
  CONSTRAINT `fk_audit_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Insertar usuario administrador por defecto
-- Password: admin123 (deberá cambiarse en producción)
INSERT INTO `usuario` (`username`, `password_hash`, `rol`, `id_referencia`, `activo`) 
VALUES ('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5NU7u8lIKKq3G', 'administrador', NULL, 1);

-- Crear usuarios para los docentes existentes (password: docente123)
INSERT INTO `usuario` (`username`, `password_hash`, `rol`, `id_referencia`, `activo`) 
SELECT CONCAT('docente', d.id_docente), '$2b$12$8gHvLKz8r4wZq6Y7ZV3Qmu5jHqYkX8qY7ZV3Qmu5jHqYkX8qY7ZV3', 'docente', d.id_docente, 1
FROM `docente` d
WHERE NOT EXISTS (SELECT 1 FROM `usuario` u WHERE u.id_referencia = d.id_docente AND u.rol = 'docente');

-- Crear usuarios para los estudiantes existentes (password: estudiante123)
INSERT INTO `usuario` (`username`, `password_hash`, `rol`, `id_referencia`, `activo`) 
SELECT CONCAT('estudiante', e.id_estudiante), '$2b$12$9iIwMKa9s5xAr7Z8AW4Rnv6kIrZlY9s5xAr7Z8AW4Rnv6kIrZlY9', 'estudiante', e.id_estudiante, 1
FROM `estudiante` e
WHERE NOT EXISTS (SELECT 1 FROM `usuario` u WHERE u.id_referencia = e.id_estudiante AND u.rol = 'estudiante');
