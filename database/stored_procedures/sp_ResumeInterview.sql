-- ============================================
-- SP: Resume Interview
-- ============================================

CREATE PROCEDURE sp_ResumeInterview
    @InterviewId INT
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE Interviews
    SET Status = 'in_progress',
        IsResumed = 1,
        UpdatedAt = GETUTCDATE()
    WHERE InterviewId = @InterviewId
      AND Status = 'interrupted';

    -- Return interview data with resume state
    SELECT 
        i.InterviewId,
        i.CandidateId,
        i.JobRole,
        i.Status,
        i.TotalQuestions,
        i.CurrentQuestionIndex,
        i.ResumeData,
        i.IsResumed,
        i.JobId,
        c.FullName,
        c.Email
    FROM Interviews i
    INNER JOIN Candidates c ON c.CandidateId = i.CandidateId
    WHERE i.InterviewId = @InterviewId;
END
GO
