-- --------------------------------------------------------
-- Host:                         127.0.0.1
-- Versión del servidor:         10.11.18-MariaDB - MariaDB Server
-- SO del servidor:              Win64
-- HeidiSQL Versión:             12.17.0.7270
-- --------------------------------------------------------

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET NAMES utf8 */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;


-- Volcando estructura de base de datos para honoris_school
CREATE DATABASE IF NOT EXISTS `honoris_school` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci */;
USE `honoris_school`;

-- Volcando estructura para tabla honoris_school.asignacion_academica
CREATE TABLE IF NOT EXISTS `asignacion_academica` (
  `id_asignacion` int(11) NOT NULL AUTO_INCREMENT,
  `id_docente` int(11) NOT NULL,
  `id_curso` int(11) NOT NULL,
  `id_grado` int(11) NOT NULL,
  `id_seccion` int(11) NOT NULL,
  `anio_lectivo` year(4) NOT NULL,
  PRIMARY KEY (`id_asignacion`),
  KEY `fk_asig_docente` (`id_docente`),
  KEY `fk_asig_curso` (`id_curso`),
  KEY `fk_asig_grado` (`id_grado`),
  KEY `fk_asig_seccion` (`id_seccion`),
  CONSTRAINT `fk_asig_curso` FOREIGN KEY (`id_curso`) REFERENCES `curso` (`id_curso`),
  CONSTRAINT `fk_asig_docente` FOREIGN KEY (`id_docente`) REFERENCES `docente` (`id_docente`),
  CONSTRAINT `fk_asig_grado` FOREIGN KEY (`id_grado`) REFERENCES `grado` (`id_grado`),
  CONSTRAINT `fk_asig_seccion` FOREIGN KEY (`id_seccion`) REFERENCES `seccion` (`id_seccion`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla honoris_school.asignacion_academica: ~5 rows (aproximadamente)
INSERT INTO `asignacion_academica` (`id_asignacion`, `id_docente`, `id_curso`, `id_grado`, `id_seccion`, `anio_lectivo`) VALUES
	(1, 1, 1, 1, 1, '2026'),
	(2, 2, 2, 2, 3, '2026'),
	(3, 3, 3, 3, 5, '2026'),
	(4, 4, 4, 4, 7, '2026'),
	(5, 1, 5, 5, 9, '2026');

-- Volcando estructura para tabla honoris_school.asistencia
CREATE TABLE IF NOT EXISTS `asistencia` (
  `id_asistencia` int(11) NOT NULL AUTO_INCREMENT,
  `fecha` date NOT NULL,
  `hora_inicio` time NOT NULL,
  `id_asignacion` int(11) NOT NULL,
  PRIMARY KEY (`id_asistencia`),
  KEY `fk_asistencia_asignacion` (`id_asignacion`),
  CONSTRAINT `fk_asistencia_asignacion` FOREIGN KEY (`id_asignacion`) REFERENCES `asignacion_academica` (`id_asignacion`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla honoris_school.asistencia: ~0 rows (aproximadamente)
INSERT INTO `asistencia` (`id_asistencia`, `fecha`, `hora_inicio`, `id_asignacion`) VALUES
	(1, '2026-07-15', '08:00:00', 1);

-- Volcando estructura para tabla honoris_school.curso
CREATE TABLE IF NOT EXISTS `curso` (
  `id_curso` int(11) NOT NULL AUTO_INCREMENT,
  `nombre_curso` varchar(100) NOT NULL,
  `descripcion` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id_curso`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla honoris_school.curso: ~5 rows (aproximadamente)
INSERT INTO `curso` (`id_curso`, `nombre_curso`, `descripcion`) VALUES
	(1, 'Matemática', 'Curso de razonamiento lógico y matemático'),
	(2, 'Comunicación', 'Desarrollo de habilidades comunicativas'),
	(3, 'Ciencia y Tecnología', 'Estudio de fenómenos científicos y tecnológicos'),
	(4, 'Historia', 'Historia del Perú y del mundo'),
	(5, 'Inglés', 'Aprendizaje del idioma inglés');

-- Volcando estructura para tabla honoris_school.detalle_asistencia
CREATE TABLE IF NOT EXISTS `detalle_asistencia` (
  `id_detalle` int(11) NOT NULL AUTO_INCREMENT,
  `estado` enum('Asistió','Falta','Tardanza','Justificado') NOT NULL,
  `observacion` varchar(255) DEFAULT NULL,
  `id_asistencia` int(11) NOT NULL,
  `id_estudiante` int(11) NOT NULL,
  PRIMARY KEY (`id_detalle`),
  KEY `fk_detalle_asistencia` (`id_asistencia`),
  KEY `fk_detalle_estudiante` (`id_estudiante`),
  CONSTRAINT `fk_detalle_asistencia` FOREIGN KEY (`id_asistencia`) REFERENCES `asistencia` (`id_asistencia`),
  CONSTRAINT `fk_detalle_estudiante` FOREIGN KEY (`id_estudiante`) REFERENCES `estudiante` (`id_estudiante`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla honoris_school.detalle_asistencia: ~5 rows (aproximadamente)
INSERT INTO `detalle_asistencia` (`id_detalle`, `estado`, `observacion`, `id_asistencia`, `id_estudiante`) VALUES
	(1, 'Asistió', '', 1, 1),
	(2, 'Tardanza', 'Llegó 10 minutos tarde', 1, 2),
	(3, 'Falta', 'No asistió a clases', 1, 3),
	(4, 'Justificado', 'Presentó certificado médico', 1, 4),
	(5, 'Asistió', '', 1, 5);

-- Volcando estructura para tabla honoris_school.docente
CREATE TABLE IF NOT EXISTS `docente` (
  `id_docente` int(11) NOT NULL AUTO_INCREMENT,
  `dni` char(8) NOT NULL,
  `nombres` varchar(100) NOT NULL,
  `apellidos` varchar(100) NOT NULL,
  `correo_electronico` varchar(150) NOT NULL,
  PRIMARY KEY (`id_docente`),
  UNIQUE KEY `dni` (`dni`),
  UNIQUE KEY `correo_electronico` (`correo_electronico`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla honoris_school.docente: ~4 rows (aproximadamente)
INSERT INTO `docente` (`id_docente`, `dni`, `nombres`, `apellidos`, `correo_electronico`) VALUES
	(1, '71234567', 'María Elena', 'Quispe Flores', 'maria.quispe@honoris.edu.pe'),
	(2, '72345678', 'Carlos Alberto', 'Ramos Pérez', 'carlos.ramos@honoris.edu.pe'),
	(3, '73456789', 'Ana Lucía', 'Gómez Huamán', 'ana.gomez@honoris.edu.pe'),
	(4, '74567890', 'José Miguel', 'Torres Díaz', 'jose.torres@honoris.edu.pe');

-- Volcando estructura para tabla honoris_school.estudiante
CREATE TABLE IF NOT EXISTS `estudiante` (
  `id_estudiante` int(11) NOT NULL AUTO_INCREMENT,
  `dni` char(8) NOT NULL,
  `nombres` varchar(100) NOT NULL,
  `apellidos` varchar(100) NOT NULL,
  `fecha_nacimiento` date NOT NULL,
  `correo_institucional` varchar(150) DEFAULT NULL,
  `id_seccion` int(11) NOT NULL,
  PRIMARY KEY (`id_estudiante`),
  UNIQUE KEY `dni` (`dni`),
  UNIQUE KEY `correo_institucional` (`correo_institucional`),
  KEY `fk_estudiante_seccion` (`id_seccion`),
  CONSTRAINT `fk_estudiante_seccion` FOREIGN KEY (`id_seccion`) REFERENCES `seccion` (`id_seccion`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla honoris_school.estudiante: ~5 rows (aproximadamente)
INSERT INTO `estudiante` (`id_estudiante`, `dni`, `nombres`, `apellidos`, `fecha_nacimiento`, `correo_institucional`, `id_seccion`) VALUES
	(1, '80123456', 'Luis Alberto', 'Mamani Quispe', '2014-05-10', 'luis.mamani@honoris.edu.pe', 1),
	(2, '81234567', 'Camila Fernanda', 'Rojas Flores', '2014-08-21', 'camila.rojas@honoris.edu.pe', 1),
	(3, '82345678', 'Diego Sebastián', 'Pérez Huamán', '2013-11-03', 'diego.perez@honoris.edu.pe', 3),
	(4, '83456789', 'Valeria Sofía', 'Condori Vargas', '2012-07-15', 'valeria.condori@honoris.edu.pe', 5),
	(5, '84567890', 'Mateo Alejandro', 'López Cárdenas', '2011-02-28', 'mateo.lopez@honoris.edu.pe', 7);

-- Volcando estructura para tabla honoris_school.grado
CREATE TABLE IF NOT EXISTS `grado` (
  `id_grado` int(11) NOT NULL AUTO_INCREMENT,
  `numero_grado` tinyint(4) NOT NULL,
  PRIMARY KEY (`id_grado`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla honoris_school.grado: ~6 rows (aproximadamente)
INSERT INTO `grado` (`id_grado`, `numero_grado`) VALUES
	(1, 1),
	(2, 2),
	(3, 3),
	(4, 4),
	(5, 5),
	(6, 6);

-- Volcando estructura para tabla honoris_school.seccion
CREATE TABLE IF NOT EXISTS `seccion` (
  `id_seccion` int(11) NOT NULL AUTO_INCREMENT,
  `letra_seccion` char(1) NOT NULL,
  `id_grado` int(11) NOT NULL,
  PRIMARY KEY (`id_seccion`),
  KEY `fk_seccion_grado` (`id_grado`),
  CONSTRAINT `fk_seccion_grado` FOREIGN KEY (`id_grado`) REFERENCES `grado` (`id_grado`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla honoris_school.seccion: ~12 rows (aproximadamente)
INSERT INTO `seccion` (`id_seccion`, `letra_seccion`, `id_grado`) VALUES
	(1, 'A', 1),
	(2, 'B', 1),
	(3, 'A', 2),
	(4, 'B', 2),
	(5, 'A', 3),
	(6, 'B', 3),
	(7, 'A', 4),
	(8, 'B', 4),
	(9, 'A', 5),
	(10, 'B', 5),
	(11, 'A', 6),
	(12, 'B', 6);

/*!40103 SET TIME_ZONE=IFNULL(@OLD_TIME_ZONE, 'system') */;
/*!40101 SET SQL_MODE=IFNULL(@OLD_SQL_MODE, '') */;
/*!40014 SET FOREIGN_KEY_CHECKS=IFNULL(@OLD_FOREIGN_KEY_CHECKS, 1) */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40111 SET SQL_NOTES=IFNULL(@OLD_SQL_NOTES, 1) */;
