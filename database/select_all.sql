-- ================================================================
-- AI Interview System - Select All Tables
-- Quick reference to view data in all tables
-- ================================================================

USE InterviewSystem;
GO

-- Master Tables
SELECT * FROM Roles;
SELECT * FROM InterviewStatuses;

-- Core Tables
SELECT * FROM Admins;
SELECT * FROM Candidates;
SELECT * FROM JobPositions;
SELECT * FROM JobQuestions;

-- Interview Tables
SELECT * FROM Interviews;
SELECT * FROM InterviewQuestions;

-- Proctoring & System Check
SELECT * FROM ProctoringEvents;
SELECT * FROM SystemCheckResults;

-- OTP
SELECT * FROM OTPVerifications;
