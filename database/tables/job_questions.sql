-- ============================================
-- Table: JobQuestions
-- Pre-generated questions per job position
-- ============================================

CREATE TABLE JobQuestions (
    JobQuestionId INT IDENTITY(1,1) PRIMARY KEY,
    JobId INT NOT NULL,
    QuestionIndex INT NOT NULL,
    QuestionText NVARCHAR(MAX) NOT NULL,
    Difficulty NVARCHAR(50) DEFAULT 'medium',  -- easy, medium, hard
    Category NVARCHAR(100),  -- technical, behavioral, system_design, problem_solving
    CreatedAt DATETIME2 DEFAULT GETUTCDATE(),
    CONSTRAINT FK_JobQuestions_JobPositions FOREIGN KEY (JobId) REFERENCES JobPositions(JobId)
);

CREATE UNIQUE INDEX IX_JobQuestions_JobId_Index ON JobQuestions(JobId, QuestionIndex);
