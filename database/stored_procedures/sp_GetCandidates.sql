-- ============================================
-- SP: Get All Candidates (for admin dropdown)
-- ============================================

CREATE PROCEDURE sp_GetCandidates
    @SearchTerm NVARCHAR(200) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        CandidateId,
        FullName,
        Email,
        Phone,
        CreatedAt
    FROM Candidates
    WHERE (@SearchTerm IS NULL 
           OR FullName LIKE '%' + @SearchTerm + '%'
           OR Email LIKE '%' + @SearchTerm + '%')
    ORDER BY FullName;
END
GO
