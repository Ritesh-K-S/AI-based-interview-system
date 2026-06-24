-- ============================================
-- SP: Get interview state for next question decision
-- Returns current interview status + the last answered question info
-- so backend can decide whether to generate follow-up or next main question
-- ============================================

CREATE OR ALTER PROCEDURE sp_GetInterviewState
    @InterviewId INT
AS
BEGIN
    SET NOCOUNT ON;

    -- Result set 1: Interview info
    SELECT 
        i.InterviewId,
        j.Title AS JobRole,
        i.JobId,
        i.TotalQuestions,
        i.CurrentQuestionIndex,
        i.Status
    FROM Interviews i
    INNER JOIN JobPositions j ON j.JobId = i.JobId
    WHERE i.InterviewId = @InterviewId;

    -- Result set 2: All questions with answers (for LLM context)
    SELECT 
        QuestionIndex,
        QuestionText,
        AnswerText,
        IsFollowUp,
        FollowUpAsked,
        JobQuestionId
    FROM InterviewQuestions
    WHERE InterviewId = @InterviewId
    ORDER BY AskedAt;
END
GO
