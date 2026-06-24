-- ================================================================
-- AI Interview System - Clear Transaction Tables
-- Deletes data from transaction tables only (preserves master data)
-- Run in order to respect FK constraints
-- ================================================================

USE InterviewSystem;
GO

-- Child tables first (deepest FK dependencies)
DELETE FROM OTPVerifications;
DELETE FROM SystemCheckResults;
DELETE FROM ProctoringEvents;
DELETE FROM InterviewQuestions;

-- Parent transaction tables
DELETE FROM Interviews;
DELETE FROM JobQuestions;
DELETE FROM JobPositions;
DELETE FROM Candidates;
DELETE FROM Admins;

-- NOT deleted (master tables):
-- Roles
-- InterviewStatuses

PRINT 'All transaction tables cleared. Master tables (Roles, InterviewStatuses) preserved.';
GO
