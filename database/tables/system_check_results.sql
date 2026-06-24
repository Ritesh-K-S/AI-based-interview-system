-- ============================================
-- Table: SystemCheckResults
-- ============================================

CREATE TABLE SystemCheckResults (
    CheckId INT IDENTITY(1,1) PRIMARY KEY,
    InterviewId INT NOT NULL,
    CameraWorking BIT DEFAULT 0,
    MicrophoneWorking BIT DEFAULT 0,
    SpeakerWorking BIT DEFAULT 0,
    FaceDetected BIT DEFAULT 0,
    BrightnessOk BIT DEFAULT 0,
    PracticeRecordingDone BIT DEFAULT 0,
    AllChecksPassed BIT DEFAULT 0,
    CheckedAt DATETIME2 DEFAULT GETUTCDATE(),
    CONSTRAINT FK_SystemCheckResults_Interviews FOREIGN KEY (InterviewId) REFERENCES Interviews(InterviewId)
);
