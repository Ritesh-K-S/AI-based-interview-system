-- ============================================
-- Table: Interviews
-- ============================================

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
