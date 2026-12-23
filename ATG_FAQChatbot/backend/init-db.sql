-- Database initialization script for Render PostgreSQL
-- This runs automatically when the database is created

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create citefaq user if not exists (Render handles this)
-- GRANT ALL PRIVILEGES ON DATABASE citefaq TO citefaq;

-- Set default search path
ALTER DATABASE citefaq SET search_path TO public;