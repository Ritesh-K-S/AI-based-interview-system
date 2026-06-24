-- ============================================
-- SP: Save answer to the last unanswered question
-- Finds the most recently asked question without an answer,
-- saves the answer text, and returns info about that question.
-- ============================================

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
        -- No unanswered question found
        SELECT NULL AS QuestionIndex, NULL AS IsFollowUp, NULL AS FollowUpAsked, 
               NULL AS QuestionText, NULL AS JobQuestionId, 0 AS Saved;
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

    SELECT 
        QuestionIndex,
        QuestionText,
        IsFollowUp,
        FollowUpAsked,
        JobQuestionId,
        1 AS Saved
    FROM InterviewQuestions
    WHERE InterviewId = @InterviewId AND QuestionIndex = @QuestionIndex;
END
GO
