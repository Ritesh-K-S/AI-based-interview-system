-- ============================================
-- SP: Mark Email Sent
-- ============================================

CREATE PROCEDURE sp_MarkEmailSent
    @InterviewId INT
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE Interviews
    SET EmailSent = 1,
        EmailSentAt = GETUTCDATE(),
        UpdatedAt = GETUTCDATE()
    WHERE InterviewId = @InterviewId;
END
GO
