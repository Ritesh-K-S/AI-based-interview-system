-- ============================================
-- SP: Admin Login (returns role name from Roles table)
-- ============================================

CREATE OR ALTER PROCEDURE sp_AdminLogin
    @Username NVARCHAR(100)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT 
        a.AdminId,
        a.Username,
        a.Email,
        a.PasswordHash,
        a.FullName,
        a.IsActive,
        r.RoleName
    FROM Admins a
    LEFT JOIN Roles r ON r.RoleId = a.RoleId
    WHERE a.Username = @Username AND a.IsActive = 1;
END
GO
