-- ============================================
-- SP: Save Interview Resume Data
-- ============================================

CREATE PROCEDURE sp_SaveInterviewResumeData
    @InterviewId INT,
    @ResumeData NVARCHAR(MAX),
    @InterruptionReason NVARCHAR(500) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE Interviews
    SET ResumeData = @ResumeData,
        InterruptedAt = GETUTCDATE(),
        InterruptionReason = ISNULL(@InterruptionReason, 'Connection lost'),
        Status = 'interrupted',
        UpdatedAt = GETUTCDATE()
    WHERE InterviewId = @InterviewId;

    SELECT @@ROWCOUNT AS RowsAffected;
END
GO
