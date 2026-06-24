-- ============================================
-- Table: ProctoringEvents
-- ============================================

CREATE TABLE ProctoringEvents (
    EventId INT IDENTITY(1,1) PRIMARY KEY,
    InterviewId INT NOT NULL,
    EventType NVARCHAR(100) NOT NULL,  -- face_missing, multiple_persons, phone_detected, tab_switch, face_covered, gaze_away, head_pose_violation, brightness_low
    Severity NVARCHAR(50) NOT NULL,  -- low, medium, high, critical
    Description NVARCHAR(500),
    FrameUrl NVARCHAR(500),
    Timestamp DATETIME2 DEFAULT GETUTCDATE(),
    CONSTRAINT FK_ProctoringEvents_Interviews FOREIGN KEY (InterviewId) REFERENCES Interviews(InterviewId)
);

CREATE INDEX IX_ProctoringEvents_InterviewId ON ProctoringEvents(InterviewId);
CREATE INDEX IX_ProctoringEvents_EventType ON ProctoringEvents(EventType);
