-- ============================================
-- SP: Verify OTP
-- Returns verification result, increments attempts
-- ============================================

CREATE PROCEDURE sp_VerifyOTP
    @Email NVARCHAR(200),
    @OtpCode NVARCHAR(10)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @OtpId INT, @StoredCode NVARCHAR(10), @Attempts INT, @MaxAttempts INT,
            @IsVerified BIT, @IsExpired BIT, @ExpiresAt DATETIME2, @InterviewId INT;

    -- Get the latest active OTP for this email
    SELECT TOP 1
        @OtpId = OtpId,
        @StoredCode = OtpCode,
        @Attempts = Attempts,
        @MaxAttempts = MaxAttempts,
        @IsVerified = IsVerified,
        @IsExpired = IsExpired,
        @ExpiresAt = ExpiresAt,
        @InterviewId = InterviewId
    FROM OTPVerifications
    WHERE Email = @Email AND IsVerified = 0 AND IsExpired = 0
    ORDER BY CreatedAt DESC;

    -- No active OTP found
    IF @OtpId IS NULL
    BEGIN
        SELECT 
            CAST(0 AS BIT) AS Verified,
            'No active OTP found. Please request a new one.' AS ErrorMessage,
            CAST(0 AS BIT) AS MaxAttemptsExceeded,
            CAST(0 AS BIT) AS Expired,
            0 AS AttemptsRemaining,
            NULL AS InterviewId;
        RETURN;
    END

    -- Check if expired by time
    IF GETUTCDATE() > @ExpiresAt
    BEGIN
        UPDATE OTPVerifications SET IsExpired = 1 WHERE OtpId = @OtpId;

        SELECT 
            CAST(0 AS BIT) AS Verified,
            'OTP has expired. Please request a new one.' AS ErrorMessage,
            CAST(0 AS BIT) AS MaxAttemptsExceeded,
            CAST(1 AS BIT) AS Expired,
            0 AS AttemptsRemaining,
            NULL AS InterviewId;
        RETURN;
    END

    -- Check if max attempts already reached
    IF @Attempts >= @MaxAttempts
    BEGIN
        UPDATE OTPVerifications SET IsExpired = 1 WHERE OtpId = @OtpId;

        SELECT 
            CAST(0 AS BIT) AS Verified,
            'Maximum attempts exceeded. Please request a new OTP.' AS ErrorMessage,
            CAST(1 AS BIT) AS MaxAttemptsExceeded,
            CAST(0 AS BIT) AS Expired,
            0 AS AttemptsRemaining,
            NULL AS InterviewId;
        RETURN;
    END

    -- Increment attempts
    UPDATE OTPVerifications SET Attempts = Attempts + 1 WHERE OtpId = @OtpId;
    SET @Attempts = @Attempts + 1;

    -- Check code match
    IF @StoredCode = @OtpCode
    BEGIN
        -- Success: mark as verified
        UPDATE OTPVerifications 
        SET IsVerified = 1, VerifiedAt = GETUTCDATE() 
        WHERE OtpId = @OtpId;

        SELECT 
            CAST(1 AS BIT) AS Verified,
            NULL AS ErrorMessage,
            CAST(0 AS BIT) AS MaxAttemptsExceeded,
            CAST(0 AS BIT) AS Expired,
            (@MaxAttempts - @Attempts) AS AttemptsRemaining,
            @InterviewId AS InterviewId;
        RETURN;
    END

    -- Wrong code
    DECLARE @Remaining INT = @MaxAttempts - @Attempts;

    -- If this was the last attempt, expire it
    IF @Remaining <= 0
    BEGIN
        UPDATE OTPVerifications SET IsExpired = 1 WHERE OtpId = @OtpId;
    END

    SELECT 
        CAST(0 AS BIT) AS Verified,
        'Invalid OTP. ' + CAST(@Remaining AS NVARCHAR(5)) + ' attempt(s) remaining.' AS ErrorMessage,
        CASE WHEN @Remaining <= 0 THEN CAST(1 AS BIT) ELSE CAST(0 AS BIT) END AS MaxAttemptsExceeded,
        CAST(0 AS BIT) AS Expired,
        @Remaining AS AttemptsRemaining,
        NULL AS InterviewId;
END
GO
