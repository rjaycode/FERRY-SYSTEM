-- Montenegro Ferry E-Ticket System Database
-- Created: November 24, 2025

-- Create database
CREATE DATABASE IF NOT EXISTS ferry_system;
USE ferry_system;

DROP TABLE IF EXISTS ticket_logs;

-- Drop User table if exists
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    unique_id VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(150) NOT NULL,
    status VARCHAR(50) NOT NULL
);

-- Settings table for storing departure time and other global settings
CREATE TABLE IF NOT EXISTS settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    setting_key VARCHAR(50) NOT NULL UNIQUE,
    setting_value VARCHAR(50) NOT NULL
);

CREATE TABLE ticket_logs (
    ticket_id INT AUTO_INCREMENT PRIMARY KEY,
    traveler_id VARCHAR(50) NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    status VARCHAR(50) NOT NULL,
    user_id INT NOT NULL,
    is_local TINYINT(1) DEFAULT 0,
    destination VARCHAR(100) NOT NULL,
    is_pwd TINYINT(1) DEFAULT 0,
    fare DECIMAL(10, 2) NOT NULL,
    departure_time TIME,
    is_verified TINYINT(1) DEFAULT 0,
    qr_filename VARCHAR(255),
    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    verified_at TIMESTAMP NULL,
    UNIQUE KEY unique_ticket (user_id, departure_time, destination),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE INDEX idx_user_id ON ticket_logs(user_id);
CREATE INDEX idx_departure_time ON ticket_logs(departure_time);
CREATE INDEX idx_is_verified ON ticket_logs(is_verified);
CREATE INDEX idx_registered_at ON ticket_logs(registered_at);

-- Verification
SELECT 'Database setup complete!' AS status;
SELECT COUNT(*) AS ticket_count FROM ticket_logs;

