CREATE DATABASE  campus_maintenance;
USE campus_maintenance;

CREATE TABLE  maintenance_requests (
    request_id INT AUTO_INCREMENT PRIMARY KEY,
    location VARCHAR(100) NOT NULL,
    description VARCHAR(255) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'open'
);