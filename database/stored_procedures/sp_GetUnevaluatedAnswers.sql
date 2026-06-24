-- ============================================
-- SP: Get Unevaluated Answers (for batch post-interview evaluation)
-- ============================================

CREATE OR ALTER PROCEDURE sp_GetUnevaluatedAnswers
    @InterviewId INT
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        QuestionId,
        QuestionIndex,
        QuestionText,
        AnswerText
    FROM InterviewQuestions
    WHERE InterviewId = @InterviewId
        AND AnswerText IS NOT NULL
        AND Score IS NULL
    ORDER BY QuestionIndex;
END
GO
