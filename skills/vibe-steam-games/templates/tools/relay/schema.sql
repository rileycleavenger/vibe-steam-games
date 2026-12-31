-- The relay's D1 database. counts: one day. reports, sessions: 90 days. reminders: for good (a few rows a year).
CREATE TABLE IF NOT EXISTS counts (day TEXT NOT NULL, kind TEXT NOT NULL, sender TEXT NOT NULL, n INTEGER NOT NULL, PRIMARY KEY (day, kind, sender));
CREATE TABLE IF NOT EXISTS reports (id TEXT PRIMARY KEY, created INTEGER NOT NULL, work_item INTEGER NOT NULL, upload_key TEXT NOT NULL, parts TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sessions (received INTEGER NOT NULL, data TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS reminders (key TEXT PRIMARY KEY, sent INTEGER NOT NULL);
