-- ============================================
-- SP: Invalidate OTP (for resend flow)
-- ============================================

CREATE PROCEDURE sp_InvalidateOTP
    @Email NVARCHAR(200)
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE OTPVerifications
    SET IsExpired = 1
    WHERE Email = @Email AND IsVerified = 0 AND IsExpired = 0;

    SELECT @@ROWCOUNT AS RowsAffected;
END
GO
