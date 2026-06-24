-- ============================================
-- SP: Get Job Positions (with filters)
-- ============================================

CREATE PROCEDURE sp_GetJobPositions
    @Status NVARCHAR(50) = NULL,
    @JobId INT = NULL
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        j.JobId,
        j.Title,
        j.Description,
        j.Department,
        j.Location,
        j.ExperienceMinYears,
        j.ExperienceMaxYears,
        j.RequiredSkills,
        j.Status,
        j.TotalOpenings,
        j.FilledCount,
        j.CreatedByAdminId,
        a.FullName AS CreatedByName,
        j.CreatedAt,
        j.UpdatedAt,
        (SELECT COUNT(*) FROM JobQuestions WHERE JobId = j.JobId) AS QuestionCount
    FROM JobPositions j
    LEFT JOIN Admins a ON a.AdminId = j.CreatedByAdminId
    WHERE (@Status IS NULL OR j.Status = @Status)
      AND (@JobId IS NULL OR j.JobId = @JobId)
    ORDER BY j.CreatedAt DESC;
END
GO
