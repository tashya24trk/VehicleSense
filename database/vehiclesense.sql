-- --------------------------------------------------------
-- Host:                         127.0.0.1
-- Server version:               8.4.3 - MySQL Community Server - GPL
-- Server OS:                    Win64
-- HeidiSQL Version:             12.8.0.6908
-- --------------------------------------------------------

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET NAMES utf8 */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;


-- Dumping database structure for vehiclesense
CREATE DATABASE IF NOT EXISTS `vehiclesense` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `vehiclesense`;

-- Dumping structure for table vehiclesense.detection_results
CREATE TABLE IF NOT EXISTS `detection_results` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `session_id` bigint NOT NULL,
  `vehicle_type` enum('bus','car','motor') COLLATE utf8mb4_unicode_ci NOT NULL,
  `vehicle_count` int NOT NULL DEFAULT '0',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `fk_detection_session` (`session_id`),
  CONSTRAINT `fk_detection_session` FOREIGN KEY (`session_id`) REFERENCES `detection_sessions` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=34 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Dumping data for table vehiclesense.detection_results: ~0 rows (approximately)
REPLACE INTO `detection_results` (`id`, `session_id`, `vehicle_type`, `vehicle_count`, `created_at`) VALUES
	(1, 1, 'bus', 0, '2026-12-28 05:08:26'),
	(2, 1, 'car', 1, '2026-12-28 05:08:26'),
	(3, 1, 'motor', 3, '2026-12-28 05:08:26'),
	(13, 5, 'bus', 0, '2026-12-28 05:18:12'),
	(14, 5, 'car', 5, '2026-12-28 05:18:12'),
	(15, 5, 'motor', 0, '2026-12-28 05:18:12'),
	(16, 6, 'bus', 1, '2026-12-28 05:23:16'),
	(17, 6, 'car', 14, '2026-12-28 05:23:16'),
	(18, 6, 'motor', 2, '2026-12-28 05:23:16'),
	(19, 7, 'bus', 0, '2026-12-28 05:43:19'),
	(20, 7, 'car', 3, '2026-12-28 05:43:19'),
	(21, 7, 'motor', 5, '2026-12-28 05:43:19'),
	(22, 8, 'bus', 0, '2026-12-28 05:43:30'),
	(23, 8, 'car', 0, '2026-12-28 05:43:30'),
	(24, 8, 'motor', 1, '2026-12-28 05:43:30'),
	(25, 9, 'bus', 0, '2026-12-28 05:43:34'),
	(26, 9, 'car', 1, '2026-12-28 05:43:34'),
	(27, 9, 'motor', 3, '2026-12-28 05:43:34'),
	(31, 11, 'bus', 0, '2026-12-28 05:43:44'),
	(32, 11, 'car', 3, '2026-12-28 05:43:44'),
	(33, 11, 'motor', 4, '2026-12-28 05:43:44');

-- Dumping structure for table vehiclesense.detection_sessions
CREATE TABLE IF NOT EXISTS `detection_sessions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `session_code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `detection_type` enum('image','video','live') COLLATE utf8mb4_unicode_ci NOT NULL,
  `source_name` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `total_vehicles` int NOT NULL DEFAULT '0',
  `processing_time_ms` int DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `session_code` (`session_code`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Dumping data for table vehiclesense.detection_sessions: ~0 rows (approximately)
REPLACE INTO `detection_sessions` (`id`, `session_code`, `detection_type`, `source_name`, `total_vehicles`, `processing_time_ms`, `created_at`) VALUES
	(1, 'VS-F465D17940FF', 'image', 'Screenshot 2026-12-28 120803.png', 4, 512, '2026-12-28 05:08:26'),
	(5, 'VS-EBA5C093FFA0', 'video', 'Screen Recording 2026-12-28 121148.mp4', 5, 0, '2026-12-28 05:18:12'),
	(6, 'VS-5AF683ECF465', 'live', 'Live Camera', 17, 0, '2026-12-28 05:23:16'),
	(7, 'VS-AB90B743897A', 'image', 'images.jpg', 8, 346, '2026-12-28 05:43:19'),
	(8, 'VS-D95DC9BB00B9', 'image', 'images.jpg', 1, 70, '2026-12-28 05:43:30'),
	(9, 'VS-2C77D3B42A2C', 'image', 'images.jpg', 4, 65, '2026-12-28 05:43:34'),
	(11, 'VS-E0F3232A70B5', 'image', 'images.jpg', 7, 73, '2026-12-28 05:43:44');

-- Dumping structure for table vehiclesense.vehicles
CREATE TABLE IF NOT EXISTS `vehicles` (
  `id` int NOT NULL AUTO_INCREMENT,
  `vehicle_type` enum('bus','car','motor') COLLATE utf8mb4_unicode_ci NOT NULL,
  `vehicle_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Dumping data for table vehiclesense.vehicles: ~0 rows (approximately)

/*!40103 SET TIME_ZONE=IFNULL(@OLD_TIME_ZONE, 'system') */;
/*!40101 SET SQL_MODE=IFNULL(@OLD_SQL_MODE, '') */;
/*!40014 SET FOREIGN_KEY_CHECKS=IFNULL(@OLD_FOREIGN_KEY_CHECKS, 1) */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40111 SET SQL_NOTES=IFNULL(@OLD_SQL_NOTES, 1) */;
