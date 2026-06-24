-- ============================================
-- Table: JobPositions
-- ============================================

CREATE TABLE JobPositions (
    JobId INT IDENTITY(1,1) PRIMARY KEY,
    Title NVARCHAR(200) NOT NULL,
    Description NVARCHAR(MAX),
    Department NVARCHAR(200),
    Location NVARCHAR(200),
    ExperienceMinYears INT DEFAULT 0,
    ExperienceMaxYears INT DEFAULT 99,
    RequiredSkills NVARCHAR(MAX),       -- comma-separated or JSON
    Status NVARCHAR(50) NOT NULL DEFAULT 'open',  -- open, closed, filled, on_hold
    TotalOpenings INT DEFAULT 1,
    FilledCount INT DEFAULT 0,
    CreatedByAdminId INT NOT NULL,
    CreatedAt DATETIME2 DEFAULT GETUTCDATE(),
    UpdatedAt DATETIME2 DEFAULT GETUTCDATE(),
    CONSTRAINT FK_JobPositions_Admins FOREIGN KEY (CreatedByAdminId) REFERENCES Admins(AdminId)
);

CREATE INDEX IX_JobPositions_Status ON JobPositions(Status);
