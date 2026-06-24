-- ============================================
-- SP: Create Candidate
-- ============================================

CREATE PROCEDURE sp_CreateCandidate
    @FullName NVARCHAR(200),
    @Email NVARCHAR(200),
    @Phone NVARCHAR(20) = NULL,
    @ResumeUrl NVARCHAR(500) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1 FROM Candidates WHERE Email = @Email)
    BEGIN
        SELECT CandidateId FROM Candidates WHERE Email = @Email;
        RETURN;
    END

    INSERT INTO Candidates (FullName, Email, Phone, ResumeUrl)
    VALUES (@FullName, @Email, @Phone, @ResumeUrl);

    SELECT SCOPE_IDENTITY() AS CandidateId;
END
GO
