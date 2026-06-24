-- ============================================
-- Table: InterviewQuestions
-- ============================================

CREATE TABLE InterviewQuestions (
    QuestionId INT IDENTITY(1,1) PRIMARY KEY,
    InterviewId INT NOT NULL,
    QuestionIndex INT NOT NULL,
    QuestionText NVARCHAR(MAX) NOT NULL,
    QuestionAudioUrl NVARCHAR(500),
    AnswerText NVARCHAR(MAX),
    AnswerAudioUrl NVARCHAR(500),
    AnswerDuration INT,  -- in seconds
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
