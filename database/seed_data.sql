-- ================================================================
-- AI Interview System - Seed Data (Run ONCE after master_setup.sql or migrate.sql)
-- ================================================================

USE InterviewSystem;
GO

-- ============================================
-- 1. Admin User (Super Admin)
-- Username: admin
-- Password: Admin@123
-- ============================================
INSERT INTO Admins (Username, Email, PasswordHash, FullName, RoleId, IsActive)
VALUES (
    'admin', 
    'admin@company.com', 
    'e541550b8f482c66a2f5f8891e0f05a8:e32ddac08d070b7acb9ab1cd44ef4278e51c976bfb75dc95d110f11dfff49918', 
    'System Administrator',
    1,  -- super_admin
    1
);

PRINT 'Admin user created. Login: admin / Admin@123 (Role: Super Admin)';
GO
