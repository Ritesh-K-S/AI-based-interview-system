-- ============================================
-- SP: Get Interview Questions
-- ============================================

CREATE OR ALTER PROCEDURE sp_GetInterviewQuestions
    @InterviewId INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT QuestionId, InterviewId, QuestionIndex, QuestionText, AnswerText,
           IsFollowUp, FollowUpAsked, JobQuestionId, Score, Feedback, AskedAt, AnsweredAt
    FROM InterviewQuestions
    WHERE InterviewId = @InterviewId
    ORDER BY AskedAt;
END
GO
