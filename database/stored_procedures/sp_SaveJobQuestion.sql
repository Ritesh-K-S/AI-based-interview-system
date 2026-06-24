-- ============================================
-- SP: Save Job Question (pre-generated)
-- ============================================

CREATE PROCEDURE sp_SaveJobQuestion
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
        SET QuestionText = @QuestionText,
            Difficulty = @Difficulty,
            Category = @Category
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
