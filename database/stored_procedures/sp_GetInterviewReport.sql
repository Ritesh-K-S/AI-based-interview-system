-- ============================================
-- SP: Get Interview Report
-- ============================================

CREATE PROCEDURE sp_GetInterviewReport
    @InterviewId INT
AS
BEGIN
    SET NOCOUNT ON;

    -- Interview Summary
    SELECT 
        i.InterviewId,
        i.JobRole,
        i.Status,
        i.TotalQuestions,
        i.CurrentQuestionIndex AS QuestionsAnswered,
        i.StartedAt,
        i.CompletedAt,
        i.Duration,
        i.OverallScore,
        i.ViolationCount,
        i.IsTerminated,
        i.TerminationReason,
        c.FullName,
        c.Email
    FROM Interviews i
    INNER JOIN Candidates c ON c.CandidateId = i.CandidateId
    WHERE i.InterviewId = @InterviewId;

    -- Questions and Answers
    SELECT 
        QuestionIndex,
        QuestionText,
        AnswerText,
        Score,
        Feedback,
        AnswerDuration
    FROM InterviewQuestions
    WHERE InterviewId = @InterviewId
    ORDER BY QuestionIndex;

    -- Proctoring Events
    SELECT 
        EventType,
        Severity,
        Description,
        Timestamp
    FROM ProctoringEvents
    WHERE InterviewId = @InterviewId
    ORDER BY Timestamp;
END
GO
