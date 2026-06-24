-- ============================================
-- SP: Save Interview Question and Answer
-- ============================================

CREATE OR ALTER PROCEDURE sp_SaveInterviewQuestion
    @InterviewId INT,
    @QuestionIndex INT,
    @QuestionText NVARCHAR(MAX),
    @QuestionAudioUrl NVARCHAR(500) = NULL,
    @AnswerText NVARCHAR(MAX) = NULL,
    @AnswerAudioUrl NVARCHAR(500) = NULL,
    @AnswerDuration INT = NULL,
    @Score DECIMAL(5,2) = NULL,
    @Feedback NVARCHAR(MAX) = NULL,
    @IsFollowUp BIT = 0,
    @FollowUpAsked BIT = 0,
    @JobQuestionId INT = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1 FROM InterviewQuestions WHERE InterviewId = @InterviewId AND QuestionIndex = @QuestionIndex)
    BEGIN
        UPDATE InterviewQuestions
        SET 
            AnswerText = ISNULL(@AnswerText, AnswerText),
            AnswerAudioUrl = ISNULL(@AnswerAudioUrl, AnswerAudioUrl),
            AnswerDuration = ISNULL(@AnswerDuration, AnswerDuration),
            Score = ISNULL(@Score, Score),
            Feedback = ISNULL(@Feedback, Feedback),
            FollowUpAsked = ISNULL(@FollowUpAsked, FollowUpAsked),
            AnsweredAt = CASE WHEN @AnswerText IS NOT NULL THEN GETUTCDATE() ELSE AnsweredAt END
        WHERE InterviewId = @InterviewId AND QuestionIndex = @QuestionIndex;
    END
    ELSE
    BEGIN
        INSERT INTO InterviewQuestions (InterviewId, QuestionIndex, QuestionText, QuestionAudioUrl, IsFollowUp, FollowUpAsked, JobQuestionId, AskedAt)
        VALUES (@InterviewId, @QuestionIndex, @QuestionText, @QuestionAudioUrl, @IsFollowUp, @FollowUpAsked, @JobQuestionId, GETUTCDATE());
    END

    SELECT SCOPE_IDENTITY() AS QuestionId;
END
GO
