-- ============================================
-- SP: Update Job Position
-- ============================================

CREATE PROCEDURE sp_UpdateJobPosition
    @JobId INT,
    @Title NVARCHAR(200) = NULL,
    @Description NVARCHAR(MAX) = NULL,
    @Department NVARCHAR(200) = NULL,
    @Location NVARCHAR(200) = NULL,
    @ExperienceMinYears INT = NULL,
    @ExperienceMaxYears INT = NULL,
    @RequiredSkills NVARCHAR(MAX) = NULL,
    @Status NVARCHAR(50) = NULL,
    @TotalOpenings INT = NULL
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE JobPositions
    SET 
        Title = ISNULL(@Title, Title),
        Description = ISNULL(@Description, Description),
        Department = ISNULL(@Department, Department),
        Location = ISNULL(@Location, Location),
        ExperienceMinYears = ISNULL(@ExperienceMinYears, ExperienceMinYears),
        ExperienceMaxYears = ISNULL(@ExperienceMaxYears, ExperienceMaxYears),
        RequiredSkills = ISNULL(@RequiredSkills, RequiredSkills),
        Status = ISNULL(@Status, Status),
        TotalOpenings = ISNULL(@TotalOpenings, TotalOpenings),
        UpdatedAt = GETUTCDATE()
    WHERE JobId = @JobId;

    SELECT @@ROWCOUNT AS RowsAffected;
END
GO
