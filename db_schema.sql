-- Adama City Brain: Database Schema for Supabase / PostgreSQL
-- Paste this script into the Supabase SQL Editor to set up the pilot database.

-- 1. Enable UUID Extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 2. Create Departments Table
CREATE TABLE departments (
    id VARCHAR(50) PRIMARY KEY, -- e.g., 'finance', 'health', 'infrastructure', etc.
    name VARCHAR(100) NOT NULL,
    status VARCHAR(20) DEFAULT 'optimal', -- 'optimal', 'stable', 'warning', 'critical'
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    key_metric_label VARCHAR(100), -- e.g., 'Budget Used' or 'Flow Rate'
    key_metric_value VARCHAR(100) -- e.g., '64%' or '94%'
);

-- Seed initial department meta
INSERT INTO departments (id, name, status, key_metric_label, key_metric_value) VALUES
('finance', 'Finance & Budget', 'optimal', 'Budget Utilized', '64%'),
('health', 'Health Services', 'optimal', 'Outpatient Rate', '+12%'),
('education', 'Education', 'stable', 'Attendance Rate', '96%'),
('infrastructure', 'Infrastructure & Roads', 'warning', 'Project Progress', '78%'),
('water', 'Water & Energy', 'stable', 'Flow Rate', '94%'),
('emergency', 'Emergency & Incidents', 'optimal', 'Active Incidents', '0')
ON CONFLICT (id) DO NOTHING;

-- 3. Create Daily/Weekly Reports Table
CREATE TABLE department_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    department_id VARCHAR(50) REFERENCES departments(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    details TEXT NOT NULL,
    submitted_by VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Seed initial report for AI test
INSERT INTO department_reports (department_id, title, details, submitted_by) VALUES
('infrastructure', 'Asphalt supply delay', 'Melka Adama road construction slowed by 15% due to asphalt delivery delays at the regional hub.', 'Abebe Kebede (Lead Engineer)'),
('finance', 'Geda district tax sync', 'Geda district completed tax digitization sync. Daily revenue tracking shows an 8% increase.', 'Tigist Alamu (Finance Director)');

-- 4. Create Mayor's Directives/Tasks Table
CREATE TABLE mayor_tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    department_id VARCHAR(50) REFERENCES departments(id) ON DELETE CASCADE,
    task_description TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'Pending', -- 'Pending', 'Completed'
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE
);

-- 5. Create Citizen Complaints Table
CREATE TABLE citizen_complaints (
    id VARCHAR(50) PRIMARY KEY, -- e.g., 'ADAMA-1024-ETH'
    title VARCHAR(200) NOT NULL,
    department_id VARCHAR(50) REFERENCES departments(id) ON DELETE SET NULL,
    description TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'Pending', -- 'Pending', 'Processing', 'Resolved'
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP WITH TIME ZONE
);

-- 6. Create AI Briefings Table
CREATE TABLE executive_briefings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    briefing_date DATE DEFAULT CURRENT_DATE UNIQUE,
    content_en TEXT NOT NULL,
    content_am TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
