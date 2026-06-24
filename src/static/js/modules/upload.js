/**
 * Upload Module
 * Handles file uploads to the backend API.
 */
const UploadModule = (() => {
    const API_BASE = "/api";

    async function uploadPracticeRecording(interviewId, blob) {
        const formData = new FormData();
        formData.append("video", blob, "practice-recording.webm");

        const response = await fetch(
            `${API_BASE}/system-check/upload-practice/${interviewId}`,
            { method: "POST", body: formData }
        );

        if (!response.ok) throw new Error("Upload failed");
        return await response.json();
    }

    async function uploadAnswerAudio(interviewId, questionIndex, blob) {
        const formData = new FormData();
        formData.append("audio", blob, "answer.webm");

        const response = await fetch(
            `${API_BASE}/interview/submit-answer-audio/${interviewId}/${questionIndex}`,
            { method: "POST", body: formData }
        );

        if (!response.ok) throw new Error("Upload failed");
        return await response.json();
    }

    async function submitSystemCheck(data) {
        const response = await fetch(`${API_BASE}/system-check/save-results`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });

        if (!response.ok) throw new Error("Submit failed");
        return await response.json();
    }

    async function sendProctoringFrame(interviewId, frameBase64) {
        const formData = new FormData();
        formData.append("interview_id", interviewId);
        formData.append("frame_base64", frameBase64);

        const response = await fetch(`${API_BASE}/proctoring/analyze-frame-base64`, {
            method: "POST",
            body: formData
        });

        if (!response.ok) throw new Error("Frame analysis failed");
        return await response.json();
    }

    async function logProctoringEvent(interviewId, eventType, severity, description) {
        const response = await fetch(`${API_BASE}/proctoring/event`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                interview_id: interviewId,
                event_type: eventType,
                severity: severity,
                description: description
            })
        });

        if (!response.ok) throw new Error("Event log failed");
        return await response.json();
    }

    async function createCandidate(fullName, email, phone) {
        const response = await fetch(`${API_BASE}/interview/candidate`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ full_name: fullName, email: email, phone: phone })
        });

        if (!response.ok) throw new Error("Candidate creation failed");
        return await response.json();
    }

    async function createInterview(candidateId, jobRole, totalQuestions = 10) {
        const response = await fetch(`${API_BASE}/interview/create`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                candidate_id: candidateId,
                job_role: jobRole,
                total_questions: totalQuestions
            })
        });

        if (!response.ok) throw new Error("Interview creation failed");
        return await response.json();
    }

    async function startInterview(interviewId) {
        const response = await fetch(`${API_BASE}/interview/start`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ interview_id: interviewId })
        });

        if (!response.ok) throw new Error("Start interview failed");
        return await response.json();
    }

    async function getNextQuestion(interviewId, previousAnswer = null) {
        const params = previousAnswer ? `?previous_answer=${encodeURIComponent(previousAnswer)}` : "";
        const response = await fetch(
            `${API_BASE}/interview/next-question/${interviewId}${params}`,
            { method: "POST" }
        );

        if (!response.ok) throw new Error("Get question failed");
        return await response.json();
    }

    async function getReport(interviewId) {
        const response = await fetch(`${API_BASE}/interview/report/${interviewId}`);
        if (!response.ok) throw new Error("Get report failed");
        return await response.json();
    }

    return {
        uploadPracticeRecording,
        uploadAnswerAudio,
        submitSystemCheck,
        sendProctoringFrame,
        logProctoringEvent,
        createCandidate,
        createInterview,
        startInterview,
        getNextQuestion,
        getReport
    };
})();
