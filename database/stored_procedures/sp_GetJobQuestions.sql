-- ============================================
-- SP: Get Job Questions
-- ============================================

CREATE PROCEDURE sp_GetJobQuestions
    @JobId INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        JobQuestionId,
        JobId,
        QuestionIndex,
        QuestionText,
        Difficulty,
        Category,
        CreatedAt
    FROM JobQuestions
    WHERE JobId = @JobId
    ORDER BY QuestionIndex;
END
GO
