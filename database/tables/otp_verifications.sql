-- ============================================
-- Table: OTPVerifications
-- ============================================

CREATE TABLE OTPVerifications (
    OtpId INT IDENTITY(1,1) PRIMARY KEY,
    Email NVARCHAR(200) NOT NULL,
    OtpCode NVARCHAR(10) NOT NULL,
    InterviewId INT NOT NULL,
    Attempts INT DEFAULT 0,
    MaxAttempts INT DEFAULT 3,
    IsVerified BIT DEFAULT 0,
    IsExpired BIT DEFAULT 0,
    ExpiresAt DATETIME2 NOT NULL,
    CreatedAt DATETIME2 DEFAULT GETUTCDATE(),
    VerifiedAt DATETIME2,
    CONSTRAINT FK_OTPVerifications_Interviews FOREIGN KEY (InterviewId) REFERENCES Interviews(InterviewId)
);

CREATE INDEX IX_OTPVerifications_Email ON OTPVerifications(Email, IsVerified, IsExpired);
