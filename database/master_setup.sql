CREATE DATABASE InterviewSystem;

-- ================================================================
-- AI Interview System - Complete Database Setup
-- Run this file ONCE on a fresh database to create all tables, 
-- indexes, and stored procedures in the correct order.
--
-- Target: SQL Server (SSMS / Azure SQL)
-- Database: InterviewSystem
-- ================================================================

USE InterviewSystem;
GO

-- ================================================================
-- DROP EXISTING (for re-run safety - uncomment if needed)
-- ================================================================
/*
-- Drop SPs
DROP PROCEDURE IF EXISTS sp_CreateCandidate;
DROP PROCEDURE IF EXISTS sp_AdminLogin;
DROP PROCEDURE IF EXISTS sp_CreateJobPosition;
DROP PROCEDURE IF EXISTS sp_GetJobPositions;
DROP PROCEDURE IF EXISTS sp_UpdateJobPosition;
DROP PROCEDURE IF EXISTS sp_SaveJobQuestion;
DROP PROCEDURE IF EXISTS sp_GetJobQuestions;
DROP PROCEDURE IF EXISTS sp_CreateInterview;
DROP PROCEDURE IF EXISTS sp_GetInterview;
DROP PROCEDURE IF EXISTS sp_GetInterviewByToken;
DROP PROCEDURE IF EXISTS sp_UpdateInterviewStatus;
DROP PROCEDURE IF EXISTS sp_SaveInterviewQuestion;
DROP PROCEDURE IF EXISTS sp_SaveProctoringEvent;
DROP PROCEDURE IF EXISTS sp_SaveSystemCheckResult;
DROP PROCEDURE IF EXISTS sp_GetInterviewReport;
DROP PROCEDURE IF EXISTS sp_SaveInterviewResumeData;
DROP PROCEDURE IF EXISTS sp_ResumeInterview;
DROP PROCEDURE IF EXISTS sp_GetCandidates;
DROP PROCEDURE IF EXISTS sp_GetAdminInterviews;
DROP PROCEDURE IF EXISTS sp_MarkEmailSent;
DROP PROCEDURE IF EXISTS sp_CreateOTP;
DROP PROCEDURE IF EXISTS sp_VerifyOTP;
DROP PROCEDURE IF EXISTS sp_InvalidateOTP;
DROP PROCEDURE IF EXISTS sp_GetInterviewQuestions;
DROP PROCEDURE IF EXISTS sp_GetUnevaluatedAnswers;
-- Drop tables (reverse FK order)
DROP TABLE IF EXISTS OTPVerifications;
DROP TABLE IF EXISTS SystemCheckResults;
DROP TABLE IF EXISTS ProctoringEvents;
DROP TABLE IF EXISTS InterviewQuestions;
DROP TABLE IF EXISTS Interviews;
DROP TABLE IF EXISTS JobQuestions;
DROP TABLE IF EXISTS JobPositions;
DROP TABLE IF EXISTS Candidates;
DROP TABLE IF EXISTS Admins;
*/

-- ================================================================
-- 1. TABLES (in FK dependency order)
-- ================================================================

-- 1.1 Admins
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Admins')
BEGIN
    CREATE TABLE Admins (
        AdminId INT IDENTITY(1,1) PRIMARY KEY,
        Username NVARCHAR(100) NOT NULL,
        Email NVARCHAR(200) NOT NULL,
        PasswordHash NVARCHAR(500) NOT NULL,
        FullName NVARCHAR(200) NOT NULL,
        IsActive BIT DEFAULT 1,
        CreatedAt DATETIME2 DEFAULT GETUTCDATE(),
        UpdatedAt DATETIME2 DEFAULT GETUTCDATE()
    );
    CREATE UNIQUE INDEX IX_Admins_Username ON Admins(Username);
    CREATE UNIQUE INDEX IX_Admins_Email ON Admins(Email);
    PRINT 'Created table: Admins';
END
GO

-- 1.2 Candidates
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Candidates')
BEGIN
    CREATE TABLE Candidates (
        CandidateId INT IDENTITY(1,1) PRIMARY KEY,
        FullName NVARCHAR(200) NOT NULL,
        Email NVARCHAR(200) NOT NULL,
        Phone NVARCHAR(20),
        ResumeUrl NVARCHAR(500),
        CreatedAt DATETIME2 DEFAULT GETUTCDATE(),
        UpdatedAt DATETIME2 DEFAULT GETUTCDATE()
    );
    CREATE UNIQUE INDEX IX_Candidates_Email ON Candidates(Email);
    PRINT 'Created table: Candidates';
END
GO

-- 1.3 JobPositions
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'JobPositions')
BEGIN
    CREATE TABLE JobPositions (
        JobId INT IDENTITY(1,1) PRIMARY KEY,
        Title NVARCHAR(200) NOT NULL,
        Description NVARCHAR(MAX),
        Department NVARCHAR(200),
        Location NVARCHAR(200),
        ExperienceMinYears INT DEFAULT 0,
        ExperienceMaxYears INT DEFAULT 99,
        RequiredSkills NVARCHAR(MAX),
        Status NVARCHAR(50) NOT NULL DEFAULT 'open',
        TotalOpenings INT DEFAULT 1,
        FilledCount INT DEFAULT 0,
        CreatedByAdminId INT NOT NULL,
        CreatedAt DATETIME2 DEFAULT GETUTCDATE(),
        UpdatedAt DATETIME2 DEFAULT GETUTCDATE(),
        CONSTRAINT FK_JobPositions_Admins FOREIGN KEY (CreatedByAdminId) REFERENCES Admins(AdminId)
    );
    CREATE INDEX IX_JobPositions_Status ON JobPositions(Status);
    PRINT 'Created table: JobPositions';
END
GO

-- 1.4 JobQuestions
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'JobQuestions')
BEGIN
    CREATE TABLE JobQuestions (
        JobQuestionId INT IDENTITY(1,1) PRIMARY KEY,
        JobId INT NOT NULL,
        QuestionIndex INT NOT NULL,
        QuestionText NVARCHAR(MAX) NOT NULL,
        Difficulty NVARCHAR(50) DEFAULT 'medium',
        Category NVARCHAR(100),
        CreatedAt DATETIME2 DEFAULT GETUTCDATE(),
        CONSTRAINT FK_JobQuestions_JobPositions FOREIGN KEY (JobId) REFERENCES JobPositions(JobId)
    );
    CREATE UNIQUE INDEX IX_JobQuestions_JobId_Index ON JobQuestions(JobId, QuestionIndex);
    PRINT 'Created table: JobQuestions';
END
GO

-- 1.5 Interviews
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Interviews')
BEGIN
    CREATE TABLE Interviews (
        InterviewId INT IDENTITY(1,1) PRIMARY KEY,
        CandidateId INT NOT NULL,
        JobId INT NOT NULL,
        Status NVARCHAR(50) NOT NULL DEFAULT 'pending',
        TotalQuestions INT DEFAULT 5,
        CurrentQuestionIndex INT DEFAULT 1,
        StartedAt DATETIME2,
        CompletedAt DATETIME2,
        Duration INT,
        OverallScore DECIMAL(5,2),
        ViolationCount INT DEFAULT 0,
        IsTerminated BIT DEFAULT 0,
        TerminationReason NVARCHAR(500),
        CreatedByAdminId INT NULL,
        InterviewToken NVARCHAR(500) NULL,
        TokenExpiresAt DATETIME2 NULL,
        ResumeData NVARCHAR(MAX) NULL,
        InterruptedAt DATETIME2 NULL,
        InterruptionReason NVARCHAR(500) NULL,
        IsResumed BIT DEFAULT 0,
        EmailSent BIT DEFAULT 0,
        EmailSentAt DATETIME2 NULL,
        CreatedAt DATETIME2 DEFAULT GETUTCDATE(),
        UpdatedAt DATETIME2 DEFAULT GETUTCDATE(),
        CONSTRAINT FK_Interviews_Candidates FOREIGN KEY (CandidateId) REFERENCES Candidates(CandidateId),
        CONSTRAINT FK_Interviews_JobPositions FOREIGN KEY (JobId) REFERENCES JobPositions(JobId),
        CONSTRAINT FK_Interviews_Admins FOREIGN KEY (CreatedByAdminId) REFERENCES Admins(AdminId)
    );
    CREATE UNIQUE INDEX IX_Interviews_Token ON Interviews(InterviewToken) WHERE InterviewToken IS NOT NULL;
    PRINT 'Created table: Interviews';
END
GO

-- 1.6 InterviewQuestions
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'InterviewQuestions')
BEGIN
    CREATE TABLE InterviewQuestions (
        QuestionId INT IDENTITY(1,1) PRIMARY KEY,
        InterviewId INT NOT NULL,
        QuestionIndex INT NOT NULL,
        QuestionText NVARCHAR(MAX) NOT NULL,
        QuestionAudioUrl NVARCHAR(500),
        AnswerText NVARCHAR(MAX),
        AnswerAudioUrl NVARCHAR(500),
        AnswerDuration INT,
        Score DECIMAL(5,2),
        Feedback NVARCHAR(MAX),
        IsFollowUp BIT DEFAULT 0,
        FollowUpAsked BIT DEFAULT 0,
        JobQuestionId INT NULL,
        AskedAt DATETIME2,
        AnsweredAt DATETIME2,
        CreatedAt DATETIME2 DEFAULT GETUTCDATE(),
        CONSTRAINT FK_InterviewQuestions_Interviews FOREIGN KEY (InterviewId) REFERENCES Interviews(InterviewId)
    );
    PRINT 'Created table: InterviewQuestions';
END
GO

-- 1.7 ProctoringEvents
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'ProctoringEvents')
BEGIN
    CREATE TABLE ProctoringEvents (
        EventId INT IDENTITY(1,1) PRIMARY KEY,
        InterviewId INT NOT NULL,
        EventType NVARCHAR(100) NOT NULL,
        Severity NVARCHAR(50) NOT NULL,
        Description NVARCHAR(500),
        FrameUrl NVARCHAR(500),
        Timestamp DATETIME2 DEFAULT GETUTCDATE(),
        CONSTRAINT FK_ProctoringEvents_Interviews FOREIGN KEY (InterviewId) REFERENCES Interviews(InterviewId)
    );
    CREATE INDEX IX_ProctoringEvents_InterviewId ON ProctoringEvents(InterviewId);
    CREATE INDEX IX_ProctoringEvents_EventType ON ProctoringEvents(EventType);
    PRINT 'Created table: ProctoringEvents';
END
GO

-- 1.8 SystemCheckResults
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'SystemCheckResults')
BEGIN
    CREATE TABLE SystemCheckResults (
        CheckId INT IDENTITY(1,1) PRIMARY KEY,
        InterviewId INT NOT NULL,
        CameraWorking BIT DEFAULT 0,
        MicrophoneWorking BIT DEFAULT 0,
        SpeakerWorking BIT DEFAULT 0,
        FaceDetected BIT DEFAULT 0,
        BrightnessOk BIT DEFAULT 0,
        PracticeRecordingDone BIT DEFAULT 0,
        AllChecksPassed BIT DEFAULT 0,
        CheckedAt DATETIME2 DEFAULT GETUTCDATE(),
        CONSTRAINT FK_SystemCheckResults_Interviews FOREIGN KEY (InterviewId) REFERENCES Interviews(InterviewId)
    );
    PRINT 'Created table: SystemCheckResults';
END
GO

-- 1.9 OTPVerifications
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'OTPVerifications')
BEGIN
    CREATE TABLE OTPVerifications (
        OtpId INT IDENTITY(1,1) PRIMARY KEY,
        Email NVARCHAR(200) NOT NULL,
        OtpCode NVARCHAR(10) NOT NULL,
        InterviewId INT NOT NULL,
        Attempts INT DEFAULT 0,
        MaxAttempts INT DEFAULT 3,
        IsVerified BIT DEFAULT 0,
        IsExpired BIT DEFAULT 0,
        ExpiresAt DATETIME2 NOT NULL,
        CreatedAt DATETIME2 DEFAULT GETUTCDATE(),
        VerifiedAt DATETIME2,
        CONSTRAINT FK_OTPVerifications_Interviews FOREIGN KEY (InterviewId) REFERENCES Interviews(InterviewId)
    );
    CREATE INDEX IX_OTPVerifications_Email ON OTPVerifications(Email, IsVerified, IsExpired);
    PRINT 'Created table: OTPVerifications';
END
GO

PRINT '========================================';
PRINT 'All tables created successfully.';
PRINT '========================================';
GO

-- ================================================================
-- 2. STORED PROCEDURES
-- ================================================================

-- 2.1 sp_CreateCandidate
CREATE OR ALTER PROCEDURE sp_CreateCandidate
    @FullName NVARCHAR(200),
    @Email NVARCHAR(200),
    @Phone NVARCHAR(20) = NULL,
    @ResumeUrl NVARCHAR(500) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1 FROM Candidates WHERE Email = @Email)
    BEGIN
        SELECT CandidateId FROM Candidates WHERE Email = @Email;
        RETURN;
    END

    INSERT INTO Candidates (FullName, Email, Phone, ResumeUrl)
    VALUES (@FullName, @Email, @Phone, @ResumeUrl);

    SELECT SCOPE_IDENTITY() AS CandidateId;
END
GO

-- 2.2 sp_AdminLogin
CREATE OR ALTER PROCEDURE sp_AdminLogin
    @Username NVARCHAR(100)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        AdminId, Username, Email, PasswordHash, FullName, IsActive
    FROM Admins
    WHERE Username = @Username AND IsActive = 1;
END
GO

-- 2.3 sp_CreateJobPosition
CREATE OR ALTER PROCEDURE sp_CreateJobPosition
    @Title NVARCHAR(200),
    @Description NVARCHAR(MAX) = NULL,
    @Department NVARCHAR(200) = NULL,
    @Location NVARCHAR(200) = NULL,
    @ExperienceMinYears INT = 0,
    @ExperienceMaxYears INT = 99,
    @RequiredSkills NVARCHAR(MAX) = NULL,
    @TotalOpenings INT = 1,
    @CreatedByAdminId INT
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO JobPositions (Title, Description, Department, Location, ExperienceMinYears, ExperienceMaxYears, RequiredSkills, TotalOpenings, CreatedByAdminId)
    VALUES (@Title, @Description, @Department, @Location, @ExperienceMinYears, @ExperienceMaxYears, @RequiredSkills, @TotalOpenings, @CreatedByAdminId);

    SELECT SCOPE_IDENTITY() AS JobId;
END
GO

-- 2.4 sp_GetJobPositions
CREATE OR ALTER PROCEDURE sp_GetJobPositions
    @Status NVARCHAR(50) = NULL,
    @JobId INT = NULL
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        j.JobId, j.Title, j.Description, j.Department, j.Location,
        j.ExperienceMinYears, j.ExperienceMaxYears, j.RequiredSkills,
        j.Status, j.TotalOpenings, j.FilledCount,
        j.CreatedByAdminId, a.FullName AS CreatedByName,
        j.CreatedAt, j.UpdatedAt,
        (SELECT COUNT(*) FROM JobQuestions WHERE JobId = j.JobId) AS QuestionCount
    FROM JobPositions j
    LEFT JOIN Admins a ON a.AdminId = j.CreatedByAdminId
    WHERE (@Status IS NULL OR j.Status = @Status)
      AND (@JobId IS NULL OR j.JobId = @JobId)
    ORDER BY j.CreatedAt DESC;
END
GO

-- 2.5 sp_UpdateJobPosition
CREATE OR ALTER PROCEDURE sp_UpdateJobPosition
    @JobId INT,
    @Title NVARCHAR(200) = NULL,
    @Description NVARCHAR(MAX) = NULL,
    @Department NVARCHAR(200) = NULL,
    @Location NVARCHAR(200) = NULL,
    @ExperienceMinYears INT = NULL,
    @ExperienceMaxYears INT = NULL,
    @RequiredSkills NVARCHAR(MAX) = NULL,
    @Status NVARCHAR(50) = NULL,
    @TotalOpenings INT = NULL
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE JobPositions
    SET 
        Title = ISNULL(@Title, Title),
        Description = ISNULL(@Description, Description),
        Department = ISNULL(@Department, Department),
        Location = ISNULL(@Location, Location),
        ExperienceMinYears = ISNULL(@ExperienceMinYears, ExperienceMinYears),
        ExperienceMaxYears = ISNULL(@ExperienceMaxYears, ExperienceMaxYears),
        RequiredSkills = ISNULL(@RequiredSkills, RequiredSkills),
        Status = ISNULL(@Status, Status),
        TotalOpenings = ISNULL(@TotalOpenings, TotalOpenings),
        UpdatedAt = GETUTCDATE()
    WHERE JobId = @JobId;

    SELECT @@ROWCOUNT AS RowsAffected;
END
GO

-- 2.6 sp_SaveJobQuestion
CREATE OR ALTER PROCEDURE sp_SaveJobQuestion
    @JobId INT,
    @QuestionIndex INT,
    @QuestionText NVARCHAR(MAX),
    @Difficulty NVARCHAR(50) = 'medium',
    @Category NVARCHAR(100) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1 FROM JobQuestions WHERE JobId = @JobId AND QuestionIndex = @QuestionIndex)
    BEGIN
        UPDATE JobQuestions
        SET QuestionText = @QuestionText, Difficulty = @Difficulty, Category = @Category
        WHERE JobId = @JobId AND QuestionIndex = @QuestionIndex;
    END
    ELSE
    BEGIN
        INSERT INTO JobQuestions (JobId, QuestionIndex, QuestionText, Difficulty, Category)
        VALUES (@JobId, @QuestionIndex, @QuestionText, @Difficulty, @Category);
    END

    SELECT SCOPE_IDENTITY() AS JobQuestionId;
END
GO

-- 2.7 sp_GetJobQuestions
CREATE OR ALTER PROCEDURE sp_GetJobQuestions
    @JobId INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT JobQuestionId, JobId, QuestionIndex, QuestionText, Difficulty, Category, CreatedAt
    FROM JobQuestions
    WHERE JobId = @JobId
    ORDER BY QuestionIndex;
END
GO

-- 2.8 sp_CreateInterview
CREATE OR ALTER PROCEDURE sp_CreateInterview
    @CandidateId INT,
    @JobId INT,
    @TotalQuestions INT = 5,
    @CreatedByAdminId INT = NULL,
    @InterviewToken NVARCHAR(500) = NULL,
    @TokenExpiresAt DATETIME2 = NULL
AS
BEGIN
    SET NOCOUNT ON;

    -- Defer any existing pending interviews for same candidate + same job
    UPDATE Interviews
    SET Status = 'deferred',
        UpdatedAt = GETUTCDATE(),
        TerminationReason = 'Superseded by new interview invitation'
    WHERE CandidateId = @CandidateId
      AND JobId = @JobId
      AND Status IN ('pending', 'system_check')
      AND IsTerminated = 0;

    INSERT INTO Interviews (CandidateId, JobId, TotalQuestions, Status, CreatedByAdminId, InterviewToken, TokenExpiresAt)
    VALUES (@CandidateId, @JobId, @TotalQuestions, 'pending', @CreatedByAdminId, @InterviewToken, @TokenExpiresAt);

    SELECT SCOPE_IDENTITY() AS InterviewId;
END
GO

-- 2.9 sp_GetInterview
CREATE OR ALTER PROCEDURE sp_GetInterview
    @InterviewId INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        i.InterviewId, i.CandidateId, i.Status,
        i.TotalQuestions, i.CurrentQuestionIndex,
        i.StartedAt, i.CompletedAt, i.Duration,
        i.OverallScore, i.ViolationCount,
        i.IsTerminated, i.TerminationReason,
        i.JobId, i.InterviewToken, i.TokenExpiresAt,
        i.ResumeData, i.InterruptedAt, i.IsResumed,
        c.FullName, c.Email,
        j.Title AS JobRole, j.Title AS JobTitle,
        j.Description AS JobDescription,
        j.Department, j.RequiredSkills
    FROM Interviews i
    INNER JOIN Candidates c ON c.CandidateId = i.CandidateId
    INNER JOIN JobPositions j ON j.JobId = i.JobId
    WHERE i.InterviewId = @InterviewId;
END
GO

-- 2.10 sp_GetInterviewByToken
CREATE OR ALTER PROCEDURE sp_GetInterviewByToken
    @InterviewToken NVARCHAR(500)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        i.InterviewId, i.CandidateId, i.Status,
        i.TotalQuestions, i.CurrentQuestionIndex,
        i.StartedAt, i.CompletedAt, i.Duration,
        i.OverallScore, i.ViolationCount,
        i.IsTerminated, i.TerminationReason,
        i.JobId, i.InterviewToken, i.TokenExpiresAt,
        i.ResumeData, i.InterruptedAt, i.InterruptionReason, i.IsResumed,
        c.FullName, c.Email,
        j.Title AS JobRole, j.Title AS JobTitle,
        j.Description AS JobDescription,
        j.Department, j.RequiredSkills
    FROM Interviews i
    INNER JOIN Candidates c ON c.CandidateId = i.CandidateId
    INNER JOIN JobPositions j ON j.JobId = i.JobId
    WHERE i.InterviewToken = @InterviewToken;
END
GO

-- 2.11 sp_UpdateInterviewStatus
CREATE OR ALTER PROCEDURE sp_UpdateInterviewStatus
    @InterviewId INT,
    @Status NVARCHAR(50),
    @CurrentQuestionIndex INT = NULL,
    @IsTerminated BIT = NULL,
    @TerminationReason NVARCHAR(500) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE Interviews
    SET 
        Status = @Status,
        CurrentQuestionIndex = ISNULL(@CurrentQuestionIndex, CurrentQuestionIndex),
        IsTerminated = ISNULL(@IsTerminated, IsTerminated),
        TerminationReason = ISNULL(@TerminationReason, TerminationReason),
        StartedAt = CASE WHEN @Status = 'in_progress' AND StartedAt IS NULL THEN GETUTCDATE() ELSE StartedAt END,
        CompletedAt = CASE WHEN @Status IN ('completed', 'terminated') THEN GETUTCDATE() ELSE CompletedAt END,
        Duration = CASE WHEN @Status IN ('completed', 'terminated') AND StartedAt IS NOT NULL THEN DATEDIFF(SECOND, StartedAt, GETUTCDATE()) ELSE Duration END,
        UpdatedAt = GETUTCDATE()
    WHERE InterviewId = @InterviewId;

    SELECT @@ROWCOUNT AS RowsAffected;
END
GO

-- 2.12 sp_SaveInterviewQuestion
CREATE OR ALTER PROCEDURE sp_SaveInterviewQuestion
    @InterviewId INT,
    @QuestionIndex INT,
    @QuestionText NVARCHAR(MAX),
    @QuestionAudioUrl NVARCHAR(500) = NULL,
    @AnswerText NVARCHAR(MAX) = NULL,
    @AnswerAudioUrl NVARCHAR(500) = NULL,
    @AnswerDuration INT = NULL,
    @Score DECIMAL(5,2) = NULL,
    @Feedback NVARCHAR(MAX) = NULL,
    @IsFollowUp BIT = 0,
    @FollowUpAsked BIT = 0,
    @JobQuestionId INT = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1 FROM InterviewQuestions WHERE InterviewId = @InterviewId AND QuestionIndex = @QuestionIndex)
    BEGIN
        UPDATE InterviewQuestions
        SET 
            AnswerText = ISNULL(@AnswerText, AnswerText),
            AnswerAudioUrl = ISNULL(@AnswerAudioUrl, AnswerAudioUrl),
            AnswerDuration = ISNULL(@AnswerDuration, AnswerDuration),
            Score = ISNULL(@Score, Score),
            Feedback = ISNULL(@Feedback, Feedback),
            FollowUpAsked = ISNULL(@FollowUpAsked, FollowUpAsked),
            AnsweredAt = CASE WHEN @AnswerText IS NOT NULL THEN GETUTCDATE() ELSE AnsweredAt END
        WHERE InterviewId = @InterviewId AND QuestionIndex = @QuestionIndex;
    END
    ELSE
    BEGIN
        INSERT INTO InterviewQuestions (InterviewId, QuestionIndex, QuestionText, QuestionAudioUrl, IsFollowUp, FollowUpAsked, JobQuestionId, AskedAt)
        VALUES (@InterviewId, @QuestionIndex, @QuestionText, @QuestionAudioUrl, @IsFollowUp, @FollowUpAsked, @JobQuestionId, GETUTCDATE());
    END

    SELECT SCOPE_IDENTITY() AS QuestionId;
END
GO

-- 2.13 sp_SaveProctoringEvent
CREATE OR ALTER PROCEDURE sp_SaveProctoringEvent
    @InterviewId INT,
    @EventType NVARCHAR(100),
    @Severity NVARCHAR(50),
    @Description NVARCHAR(500) = NULL,
    @FrameUrl NVARCHAR(500) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO ProctoringEvents (InterviewId, EventType, Severity, Description, FrameUrl)
    VALUES (@InterviewId, @EventType, @Severity, @Description, @FrameUrl);

    UPDATE Interviews
    SET ViolationCount = ViolationCount + 1, UpdatedAt = GETUTCDATE()
    WHERE InterviewId = @InterviewId;

    SELECT ViolationCount FROM Interviews WHERE InterviewId = @InterviewId;
END
GO

-- 2.14 sp_SaveSystemCheckResult
CREATE OR ALTER PROCEDURE sp_SaveSystemCheckResult
    @InterviewId INT,
    @CameraWorking BIT,
    @MicrophoneWorking BIT,
    @SpeakerWorking BIT,
    @FaceDetected BIT,
    @BrightnessOk BIT,
    @PracticeRecordingDone BIT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @AllPassed BIT = 0;
    IF @CameraWorking = 1 AND @MicrophoneWorking = 1 AND @SpeakerWorking = 1 
       AND @FaceDetected = 1 AND @BrightnessOk = 1 AND @PracticeRecordingDone = 1
        SET @AllPassed = 1;

    IF EXISTS (SELECT 1 FROM SystemCheckResults WHERE InterviewId = @InterviewId)
    BEGIN
        UPDATE SystemCheckResults
        SET CameraWorking = @CameraWorking, MicrophoneWorking = @MicrophoneWorking,
            SpeakerWorking = @SpeakerWorking, FaceDetected = @FaceDetected,
            BrightnessOk = @BrightnessOk, PracticeRecordingDone = @PracticeRecordingDone,
            AllChecksPassed = @AllPassed, CheckedAt = GETUTCDATE()
        WHERE InterviewId = @InterviewId;
    END
    ELSE
    BEGIN
        INSERT INTO SystemCheckResults (InterviewId, CameraWorking, MicrophoneWorking, SpeakerWorking, FaceDetected, BrightnessOk, PracticeRecordingDone, AllChecksPassed)
        VALUES (@InterviewId, @CameraWorking, @MicrophoneWorking, @SpeakerWorking, @FaceDetected, @BrightnessOk, @PracticeRecordingDone, @AllPassed);
    END

    SELECT @AllPassed AS AllChecksPassed;
END
GO

-- 2.15 sp_GetInterviewReport
CREATE OR ALTER PROCEDURE sp_GetInterviewReport
    @InterviewId INT
AS
BEGIN
    SET NOCOUNT ON;

    -- Result set 1: Interview summary
    SELECT 
        i.InterviewId, j.Title AS JobRole, i.Status, i.TotalQuestions,
        i.CurrentQuestionIndex AS QuestionsAnswered,
        i.StartedAt, i.CompletedAt, i.Duration,
        i.OverallScore, i.ViolationCount,
        i.IsTerminated, i.TerminationReason,
        c.FullName, c.Email,
        j.Title AS JobTitle, j.Department
    FROM Interviews i
    INNER JOIN Candidates c ON c.CandidateId = i.CandidateId
    INNER JOIN JobPositions j ON j.JobId = i.JobId
    WHERE i.InterviewId = @InterviewId;

    -- Result set 2: Questions and answers
    SELECT QuestionIndex, QuestionText, AnswerText, Score, Feedback,
           IsFollowUp, JobQuestionId, AnswerDuration, AskedAt, AnsweredAt
    FROM InterviewQuestions
    WHERE InterviewId = @InterviewId
    ORDER BY QuestionIndex;

    -- Result set 3: Proctoring events
    SELECT EventType, Severity, Description, Timestamp
    FROM ProctoringEvents
    WHERE InterviewId = @InterviewId
    ORDER BY Timestamp;
END
GO

-- 2.16 sp_SaveInterviewResumeData
CREATE OR ALTER PROCEDURE sp_SaveInterviewResumeData
    @InterviewId INT,
    @ResumeData NVARCHAR(MAX),
    @InterruptionReason NVARCHAR(500) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE Interviews
    SET ResumeData = @ResumeData,
        InterruptedAt = GETUTCDATE(),
        InterruptionReason = ISNULL(@InterruptionReason, 'Connection lost'),
        Status = 'interrupted',
        UpdatedAt = GETUTCDATE()
    WHERE InterviewId = @InterviewId;

    SELECT @@ROWCOUNT AS RowsAffected;
END
GO

-- 2.17 sp_ResumeInterview
CREATE OR ALTER PROCEDURE sp_ResumeInterview
    @InterviewId INT
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE Interviews
    SET Status = 'in_progress', IsResumed = 1, UpdatedAt = GETUTCDATE()
    WHERE InterviewId = @InterviewId AND Status = 'interrupted';

    SELECT 
        i.InterviewId, i.CandidateId, j.Title AS JobRole, i.Status,
        i.TotalQuestions, i.CurrentQuestionIndex,
        i.ResumeData, i.IsResumed, i.JobId,
        c.FullName, c.Email
    FROM Interviews i
    INNER JOIN Candidates c ON c.CandidateId = i.CandidateId
    INNER JOIN JobPositions j ON j.JobId = i.JobId
    WHERE i.InterviewId = @InterviewId;
END
GO

-- 2.18 sp_GetCandidates
CREATE OR ALTER PROCEDURE sp_GetCandidates
    @SearchTerm NVARCHAR(200) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    SELECT CandidateId, FullName, Email, Phone, CreatedAt
    FROM Candidates
    WHERE (@SearchTerm IS NULL 
           OR FullName LIKE '%' + @SearchTerm + '%'
           OR Email LIKE '%' + @SearchTerm + '%')
    ORDER BY FullName;
END
GO

-- 2.19 sp_GetAdminInterviews
CREATE OR ALTER PROCEDURE sp_GetAdminInterviews
    @AdminId INT = NULL,
    @JobId INT = NULL,
    @Status NVARCHAR(50) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        i.InterviewId, i.CandidateId,
        c.FullName AS CandidateName, c.Email AS CandidateEmail,
        j.Title AS JobRole, i.JobId, j.Title AS JobTitle,
        i.Status, i.TotalQuestions, i.CurrentQuestionIndex,
        i.StartedAt, i.CompletedAt, i.Duration,
        i.OverallScore, i.ViolationCount,
        i.IsTerminated, i.TerminationReason,
        i.EmailSent, i.EmailSentAt, i.TokenExpiresAt,
        i.IsResumed, i.CreatedAt
    FROM Interviews i
    INNER JOIN Candidates c ON c.CandidateId = i.CandidateId
    INNER JOIN JobPositions j ON j.JobId = i.JobId
    WHERE (@AdminId IS NULL OR i.CreatedByAdminId = @AdminId)
      AND (@JobId IS NULL OR i.JobId = @JobId)
      AND (@Status IS NULL OR i.Status = @Status)
    ORDER BY i.CreatedAt DESC;
END
GO

-- 2.20 sp_MarkEmailSent
CREATE OR ALTER PROCEDURE sp_MarkEmailSent
    @InterviewId INT
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE Interviews
    SET EmailSent = 1, EmailSentAt = GETUTCDATE(), UpdatedAt = GETUTCDATE()
    WHERE InterviewId = @InterviewId;
END
GO

-- 2.21 sp_CreateOTP
CREATE OR ALTER PROCEDURE sp_CreateOTP
    @Email NVARCHAR(200),
    @OtpCode NVARCHAR(10),
    @InterviewId INT,
    @MaxAttempts INT = 3,
    @ExpiresAt DATETIME2
AS
BEGIN
    SET NOCOUNT ON;

    -- Expire all previous active OTPs for this email
    UPDATE OTPVerifications
    SET IsExpired = 1
    WHERE Email = @Email AND IsVerified = 0 AND IsExpired = 0;

    INSERT INTO OTPVerifications (Email, OtpCode, InterviewId, MaxAttempts, ExpiresAt)
    VALUES (@Email, @OtpCode, @InterviewId, @MaxAttempts, @ExpiresAt);

    SELECT SCOPE_IDENTITY() AS OtpId;
END
GO

-- 2.22 sp_VerifyOTP
CREATE OR ALTER PROCEDURE sp_VerifyOTP
    @Email NVARCHAR(200),
    @OtpCode NVARCHAR(10)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @OtpId INT, @StoredCode NVARCHAR(10), @Attempts INT, @MaxAttempts INT,
            @ExpiresAt DATETIME2, @InterviewId INT;

    SELECT TOP 1
        @OtpId = OtpId, @StoredCode = OtpCode,
        @Attempts = Attempts, @MaxAttempts = MaxAttempts,
        @ExpiresAt = ExpiresAt, @InterviewId = InterviewId
    FROM OTPVerifications
    WHERE Email = @Email AND IsVerified = 0 AND IsExpired = 0
    ORDER BY CreatedAt DESC;

    -- No active OTP
    IF @OtpId IS NULL
    BEGIN
        SELECT CAST(0 AS BIT) AS Verified, 'No active OTP found. Please request a new one.' AS ErrorMessage,
               CAST(0 AS BIT) AS MaxAttemptsExceeded, CAST(0 AS BIT) AS Expired, 0 AS AttemptsRemaining, NULL AS InterviewId;
        RETURN;
    END

    -- Expired by time
    IF GETUTCDATE() > @ExpiresAt
    BEGIN
        UPDATE OTPVerifications SET IsExpired = 1 WHERE OtpId = @OtpId;
        SELECT CAST(0 AS BIT) AS Verified, 'OTP has expired. Please request a new one.' AS ErrorMessage,
               CAST(0 AS BIT) AS MaxAttemptsExceeded, CAST(1 AS BIT) AS Expired, 0 AS AttemptsRemaining, NULL AS InterviewId;
        RETURN;
    END

    -- Max attempts reached
    IF @Attempts >= @MaxAttempts
    BEGIN
        UPDATE OTPVerifications SET IsExpired = 1 WHERE OtpId = @OtpId;
        SELECT CAST(0 AS BIT) AS Verified, 'Maximum attempts exceeded. Please request a new OTP.' AS ErrorMessage,
               CAST(1 AS BIT) AS MaxAttemptsExceeded, CAST(0 AS BIT) AS Expired, 0 AS AttemptsRemaining, NULL AS InterviewId;
        RETURN;
    END

    -- Increment attempts
    UPDATE OTPVerifications SET Attempts = Attempts + 1 WHERE OtpId = @OtpId;
    SET @Attempts = @Attempts + 1;

    -- Correct code
    IF @StoredCode = @OtpCode
    BEGIN
        UPDATE OTPVerifications SET IsVerified = 1, VerifiedAt = GETUTCDATE() WHERE OtpId = @OtpId;
        SELECT CAST(1 AS BIT) AS Verified, NULL AS ErrorMessage,
               CAST(0 AS BIT) AS MaxAttemptsExceeded, CAST(0 AS BIT) AS Expired,
               (@MaxAttempts - @Attempts) AS AttemptsRemaining, @InterviewId AS InterviewId;
        RETURN;
    END

    -- Wrong code
    DECLARE @Remaining INT = @MaxAttempts - @Attempts;
    IF @Remaining <= 0
        UPDATE OTPVerifications SET IsExpired = 1 WHERE OtpId = @OtpId;

    SELECT CAST(0 AS BIT) AS Verified,
           'Invalid OTP. ' + CAST(@Remaining AS NVARCHAR(5)) + ' attempt(s) remaining.' AS ErrorMessage,
           CASE WHEN @Remaining <= 0 THEN CAST(1 AS BIT) ELSE CAST(0 AS BIT) END AS MaxAttemptsExceeded,
           CAST(0 AS BIT) AS Expired, @Remaining AS AttemptsRemaining, NULL AS InterviewId;
END
GO

-- 2.23 sp_InvalidateOTP
CREATE OR ALTER PROCEDURE sp_InvalidateOTP
    @Email NVARCHAR(200)
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE OTPVerifications
    SET IsExpired = 1
    WHERE Email = @Email AND IsVerified = 0 AND IsExpired = 0;

    SELECT @@ROWCOUNT AS RowsAffected;
END
GO

-- 2.24 sp_GetInterviewQuestions
CREATE OR ALTER PROCEDURE sp_GetInterviewQuestions
    @InterviewId INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        QuestionId, InterviewId, QuestionIndex, QuestionText, AnswerText,
        IsFollowUp, FollowUpAsked, MainQuestionIndex,
        Score, Feedback, AskedAt, AnsweredAt
    FROM InterviewQuestions
    WHERE InterviewId = @InterviewId
    ORDER BY QuestionIndex;
END
GO

-- 2.25 sp_GetUnevaluatedAnswers
CREATE OR ALTER PROCEDURE sp_GetUnevaluatedAnswers
    @InterviewId INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        QuestionId, QuestionIndex, QuestionText, AnswerText
    FROM InterviewQuestions
    WHERE InterviewId = @InterviewId
        AND AnswerText IS NOT NULL
        AND Score IS NULL
    ORDER BY QuestionIndex;
END
GO

-- 2.26 sp_SaveAnswerToLastQuestion
CREATE OR ALTER PROCEDURE sp_SaveAnswerToLastQuestion
    @InterviewId INT,
    @AnswerText NVARCHAR(MAX)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @QuestionIndex INT, @IsFollowUp BIT, @QuestionText NVARCHAR(MAX);

    -- Find the last asked question that has no answer (most recent by AskedAt)
    SELECT TOP 1
        @QuestionIndex = QuestionIndex,
        @IsFollowUp = ISNULL(IsFollowUp, 0),
        @QuestionText = QuestionText
    FROM InterviewQuestions
    WHERE InterviewId = @InterviewId AND AnswerText IS NULL
    ORDER BY AskedAt DESC;

    IF @QuestionIndex IS NULL
    BEGIN
        SELECT NULL AS QuestionIndex, NULL AS IsFollowUp, NULL AS FollowUpAsked, NULL AS QuestionText, 0 AS Saved;
        RETURN;
    END

    -- Save the answer and mark FollowUpAsked = 1 for main questions
    IF @IsFollowUp = 0
    BEGIN
        UPDATE InterviewQuestions
        SET AnswerText = @AnswerText,
            FollowUpAsked = 1,
            AnsweredAt = GETUTCDATE()
        WHERE InterviewId = @InterviewId AND QuestionIndex = @QuestionIndex;
    END
    ELSE
    BEGIN
        UPDATE InterviewQuestions
        SET AnswerText = @AnswerText,
            AnsweredAt = GETUTCDATE()
        WHERE InterviewId = @InterviewId AND QuestionIndex = @QuestionIndex;
    END

    -- Return the question info so backend knows what was answered
    SELECT 
        QuestionIndex,
        QuestionText,
        IsFollowUp,
        FollowUpAsked,
        MainQuestionIndex,
        1 AS Saved
    FROM InterviewQuestions
    WHERE InterviewId = @InterviewId AND QuestionIndex = @QuestionIndex;
END
GO

-- 2.27 sp_GetInterviewState
CREATE OR ALTER PROCEDURE sp_GetInterviewState
    @InterviewId INT
AS
BEGIN
    SET NOCOUNT ON;

    -- Result set 1: Interview info
    SELECT 
        i.InterviewId,
        i.JobRole,
        i.JobId,
        i.TotalQuestions,
        i.CurrentQuestionIndex,
        i.Status
    FROM Interviews i
    WHERE i.InterviewId = @InterviewId;

    -- Result set 2: All questions with answers (for LLM context, ordered by AskedAt)
    SELECT 
        QuestionIndex,
        QuestionText,
        AnswerText,
        IsFollowUp,
        FollowUpAsked,
        MainQuestionIndex
    FROM InterviewQuestions
    WHERE InterviewId = @InterviewId
    ORDER BY AskedAt;
END
GO

-- ================================================================
PRINT '========================================';
PRINT 'All stored procedures created successfully.';
PRINT '========================================';
PRINT 'Database setup complete!';
GO
