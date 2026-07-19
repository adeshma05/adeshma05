-- Industrial IoT - TimescaleDB Initialization
-- This script creates the initial database and extensions

-- Create the main database if it doesn't exist
SELECT 'CREATE DATABASE iiot'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'iiot')\;

-- Connect to the iiot database
\c iiot

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create schema for IIoT data
CREATE SCHEMA IF NOT EXISTS iiot;

-- Set search path
ALTER DATABASE iiot SET search_path TO iiot,public;

-- Create keycloak database for authentication
SELECT 'CREATE DATABASE keycloak'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'keycloak')\;

-- Create kong database for API gateway
SELECT 'CREATE DATABASE kong'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'kong')\;

-- Grant permissions (for development)
GRANT ALL PRIVILEGES ON DATABASE iiot TO postgres;
GRANT ALL PRIVILEGES ON DATABASE keycloak TO postgres;
GRANT ALL PRIVILEGES ON DATABASE kong TO postgres;
