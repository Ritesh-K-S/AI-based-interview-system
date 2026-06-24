-- ============================================
-- SP: Get Admin Interviews (all interviews with details for admin dashboard)
-- ============================================

CREATE PROCEDURE sp_GetAdminInterviews
    @AdminId INT = NULL,
    @JobId INT = NULL,
    @Status NVARCHAR(50) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        i.InterviewId,
        i.CandidateId,
        c.FullName AS CandidateName,
        c.Email AS CandidateEmail,
        i.JobRole,
        i.JobId,
        j.Title AS JobTitle,
        i.Status,
        i.TotalQuestions,
        i.CurrentQuestionIndex,
        i.StartedAt,
        i.CompletedAt,
        i.Duration,
        i.OverallScore,
        i.ViolationCount,
        i.IsTerminated,
        i.TerminationReason,
        i.EmailSent,
        i.EmailSentAt,
        i.TokenExpiresAt,
        i.IsResumed,
        i.CreatedAt
    FROM Interviews i
    INNER JOIN Candidates c ON c.CandidateId = i.CandidateId
    LEFT JOIN JobPositions j ON j.JobId = i.JobId
    WHERE (@AdminId IS NULL OR i.CreatedByAdminId = @AdminId)
      AND (@JobId IS NULL OR i.JobId = @JobId)
      AND (@Status IS NULL OR i.Status = @Status)
    ORDER BY i.CreatedAt DESC;
END
GO
