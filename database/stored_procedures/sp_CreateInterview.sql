-- ============================================
-- SP: Create Interview
-- Defers existing pending interviews for same candidate+job before creating new one
-- ============================================

CREATE OR ALTER PROCEDURE sp_CreateInterview
    @CandidateId INT,
    @JobId INT,
    @TotalQuestions INT = 5,
    @CreatedByAdminId INT = NULL,
    @InterviewToken NVARCHAR(500) = NULL,
    @TokenExpiresAt DATETIME2 = NULL
AS
BEGIN
    SET NOCOUNT ON;

    -- Defer any existing pending/system_check interviews for same candidate + same job
    UPDATE Interviews
    SET Status = 'deferred',
        UpdatedAt = GETUTCDATE(),
        TerminationReason = 'Superseded by new interview invitation'
    WHERE CandidateId = @CandidateId
      AND JobId = @JobId
      AND Status IN ('pending', 'system_check')
      AND IsTerminated = 0;

    INSERT INTO Interviews (CandidateId, JobId, TotalQuestions, Status, CreatedByAdminId, InterviewToken, TokenExpiresAt)
    VALUES (@CandidateId, @JobId, @TotalQuestions, 'pending', @CreatedByAdminId, @InterviewToken, @TokenExpiresAt);

    SELECT SCOPE_IDENTITY() AS InterviewId;
END
GO
