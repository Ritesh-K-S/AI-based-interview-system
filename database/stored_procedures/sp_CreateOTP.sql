-- ============================================
-- SP: Create OTP
-- Invalidates any previous active OTPs for same email
-- ============================================

CREATE PROCEDURE sp_CreateOTP
    @Email NVARCHAR(200),
    @OtpCode NVARCHAR(10),
    @InterviewId INT,
    @MaxAttempts INT = 3,
    @ExpiresAt DATETIME2
AS
BEGIN
    SET NOCOUNT ON;

    -- Expire all previous active OTPs for this email
    UPDATE OTPVerifications
    SET IsExpired = 1
    WHERE Email = @Email AND IsVerified = 0 AND IsExpired = 0;

    -- Insert new OTP
    INSERT INTO OTPVerifications (Email, OtpCode, InterviewId, MaxAttempts, ExpiresAt)
    VALUES (@Email, @OtpCode, @InterviewId, @MaxAttempts, @ExpiresAt);

    SELECT SCOPE_IDENTITY() AS OtpId;
END
GO
