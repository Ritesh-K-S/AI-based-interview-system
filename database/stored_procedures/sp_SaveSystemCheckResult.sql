-- ============================================
-- SP: Save System Check Results
-- ============================================

CREATE PROCEDURE sp_SaveSystemCheckResult
    @InterviewId INT,
    @CameraWorking BIT,
    @MicrophoneWorking BIT,
    @SpeakerWorking BIT,
    @FaceDetected BIT,
    @BrightnessOk BIT,
    @PracticeRecordingDone BIT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @AllPassed BIT = 0;
    IF @CameraWorking = 1 AND @MicrophoneWorking = 1 AND @SpeakerWorking = 1 
       AND @FaceDetected = 1 AND @BrightnessOk = 1 AND @PracticeRecordingDone = 1
        SET @AllPassed = 1;

    IF EXISTS (SELECT 1 FROM SystemCheckResults WHERE InterviewId = @InterviewId)
    BEGIN
        UPDATE SystemCheckResults
        SET CameraWorking = @CameraWorking,
            MicrophoneWorking = @MicrophoneWorking,
            SpeakerWorking = @SpeakerWorking,
            FaceDetected = @FaceDetected,
            BrightnessOk = @BrightnessOk,
            PracticeRecordingDone = @PracticeRecordingDone,
            AllChecksPassed = @AllPassed,
            CheckedAt = GETUTCDATE()
        WHERE InterviewId = @InterviewId;
    END
    ELSE
    BEGIN
        INSERT INTO SystemCheckResults (InterviewId, CameraWorking, MicrophoneWorking, SpeakerWorking, FaceDetected, BrightnessOk, PracticeRecordingDone, AllChecksPassed)
        VALUES (@InterviewId, @CameraWorking, @MicrophoneWorking, @SpeakerWorking, @FaceDetected, @BrightnessOk, @PracticeRecordingDone, @AllPassed);
    END

    SELECT @AllPassed AS AllChecksPassed;
END
GO
