-- ============================================
-- SP: Save Proctoring Event
-- ============================================

CREATE PROCEDURE sp_SaveProctoringEvent
    @InterviewId INT,
    @EventType NVARCHAR(100),
    @Severity NVARCHAR(50),
    @Description NVARCHAR(500) = NULL,
    @FrameUrl NVARCHAR(500) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO ProctoringEvents (InterviewId, EventType, Severity, Description, FrameUrl)
    VALUES (@InterviewId, @EventType, @Severity, @Description, @FrameUrl);

    -- Increment violation count
    UPDATE Interviews
    SET ViolationCount = ViolationCount + 1,
        UpdatedAt = GETUTCDATE()
    WHERE InterviewId = @InterviewId;

    -- Return updated violation count
    SELECT ViolationCount FROM Interviews WHERE InterviewId = @InterviewId;
END
GO
