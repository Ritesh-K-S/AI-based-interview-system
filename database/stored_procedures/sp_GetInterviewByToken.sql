-- ============================================
-- SP: Get Interview by Token (for candidate link validation)
-- ============================================

CREATE OR ALTER PROCEDURE sp_GetInterviewByToken
    @InterviewToken NVARCHAR(500)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        i.InterviewId, i.CandidateId, i.Status,
        i.TotalQuestions, i.CurrentQuestionIndex,
        i.StartedAt, i.CompletedAt, i.Duration,
        i.OverallScore, i.ViolationCount,
        i.IsTerminated, i.TerminationReason,
        i.JobId, i.InterviewToken, i.TokenExpiresAt,
        i.ResumeData, i.InterruptedAt, i.InterruptionReason, i.IsResumed,
        c.FullName, c.Email,
        j.Title AS JobRole, j.Title AS JobTitle,
        j.Description AS JobDescription,
        j.Department, j.RequiredSkills
    FROM Interviews i
    INNER JOIN Candidates c ON c.CandidateId = i.CandidateId
    INNER JOIN JobPositions j ON j.JobId = i.JobId
    WHERE i.InterviewToken = @InterviewToken;
END
GO
