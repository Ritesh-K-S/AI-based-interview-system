-- ============================================
-- SP: Create Job Position
-- ============================================

CREATE PROCEDURE sp_CreateJobPosition
    @Title NVARCHAR(200),
    @Description NVARCHAR(MAX) = NULL,
    @Department NVARCHAR(200) = NULL,
    @Location NVARCHAR(200) = NULL,
    @ExperienceMinYears INT = 0,
    @ExperienceMaxYears INT = 99,
    @RequiredSkills NVARCHAR(MAX) = NULL,
    @TotalOpenings INT = 1,
    @CreatedByAdminId INT
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO JobPositions (Title, Description, Department, Location, ExperienceMinYears, ExperienceMaxYears, RequiredSkills, TotalOpenings, CreatedByAdminId)
    VALUES (@Title, @Description, @Department, @Location, @ExperienceMinYears, @ExperienceMaxYears, @RequiredSkills, @TotalOpenings, @CreatedByAdminId);

    SELECT SCOPE_IDENTITY() AS JobId;
END
GO
