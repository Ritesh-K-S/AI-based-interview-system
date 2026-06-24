-- ============================================
-- SP: Update Interview Status
-- ============================================

CREATE OR ALTER PROCEDURE sp_UpdateInterviewStatus
    @InterviewId INT,
    @Status NVARCHAR(50),
    @CurrentQuestionIndex INT = NULL,
    @IsTerminated BIT = NULL,
    @TerminationReason NVARCHAR(500) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE Interviews
    SET 
        Status = @Status,
        CurrentQuestionIndex = ISNULL(@CurrentQuestionIndex, CurrentQuestionIndex),
        IsTerminated = ISNULL(@IsTerminated, IsTerminated),
        TerminationReason = ISNULL(@TerminationReason, TerminationReason),
        StartedAt = CASE WHEN @Status = 'in_progress' AND StartedAt IS NULL THEN GETUTCDATE() ELSE StartedAt END,
        CompletedAt = CASE WHEN @Status IN ('completed', 'terminated') THEN GETUTCDATE() ELSE CompletedAt END,
        Duration = CASE WHEN @Status IN ('completed', 'terminated') AND StartedAt IS NOT NULL THEN DATEDIFF(SECOND, StartedAt, GETUTCDATE()) ELSE Duration END,
        UpdatedAt = GETUTCDATE()
    WHERE InterviewId = @InterviewId;

    SELECT @@ROWCOUNT AS RowsAffected;
END
GO
