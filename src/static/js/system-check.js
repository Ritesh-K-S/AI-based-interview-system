/**
 * System Check Page Controller
 * Orchestrates all system checks before the interview begins.
 */
(function () {
    // State
    const checkState = {
        camera: false,
        microphone: false,
        speaker: false,
        face: false,
        brightness: false,
        permission: false,
        recording: false
    };

    let interviewId = null;
    let brightnessCheckInterval = null;

    // DOM elements
    const videoEl = document.getElementById("videoPreview");
    const faceGuideEl = document.getElementById("faceGuide");
    const faceInstructionEl = document.getElementById("faceInstruction");
    const brightnessLevelEl = document.getElementById("brightnessLevel");
    const brightnessTextEl = document.getElementById("brightnessText");
    const micLevelEl = document.getElementById("micLevel");
    const playbackSection = document.getElementById("playbackSection");
    const practicePlayback = document.getElementById("practicePlayback");
    const btnContinue = document.getElementById("btnContinue");
    const continueMessage = document.getElementById("continueMessage");

    // ============================================
    // Initialization
    // ============================================

    async function init() {
        // Get interview ID from URL params or create one
        const params = new URLSearchParams(window.location.search);
        interviewId = params.get("interview_id");

        if (!interviewId) {
            // Auto-create a candidate and interview for testing
            try {
                const API = "/api/interview";

                // Create candidate
                const candRes = await fetch(`${API}/candidate`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        full_name: "Test Candidate",
                        email: "test@example.com",
                        phone: "0000000000"
                    })
                });
                const candData = await candRes.json();
                const candidateId = candData.candidate_id;

                // Create interview
                const intRes = await fetch(`${API}/create`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        candidate_id: candidateId,
                        job_role: "Software Engineer",
                        total_questions: 5
                    })
                });
                const intData = await intRes.json();
                interviewId = intData.interview_id;

                // Update URL so refresh keeps the same interview
                window.history.replaceState(null, "", `?interview_id=${interviewId}`);
                console.log(`[SystemCheck] Created interview ${interviewId} for candidate ${candidateId}`);
            } catch (err) {
                console.error("Failed to create interview:", err);
                interviewId = 1;
            }
        }

        await initCamera();
        await initFaceDetection();
        initMicrophone();
        initSpeaker();
        initRecording();
        initTabDetection();
        startBrightnessCheck();
    }

    // ============================================
    // Camera
    // ============================================

    async function initCamera() {
        const result = await CameraModule.init(videoEl);
        if (result.success) {
            updateCheck("camera", true, "Working");
            updateCheck("permission", true, "Granted");
            checkState.camera = true;
            checkState.permission = true;

            // Check audio tracks in stream
            const audioTracks = result.stream.getAudioTracks();
            if (audioTracks.length > 0 && audioTracks[0].enabled) {
                if (audioTracks[0].muted) {
                    updateCheck("mic", false, "Mic blocked by OS — check Windows Privacy Settings");
                    checkState.microphone = false;

                    // Listen for unmute event (OS grants access later)
                    audioTracks[0].addEventListener("unmute", () => {
                        console.log("[Camera] Audio track unmuted!");
                        updateCheck("mic", true, "Working");
                        checkState.microphone = true;
                        evaluateAllChecks();
                    });
                } else {
                    updateCheck("mic", true, "Connected");
                    checkState.microphone = true;
                }
            }
        } else {
            updateCheck("camera", false, "Failed: " + result.error);
            updateCheck("permission", false, "Denied");
        }
    }

    // ============================================
    // Face Detection
    // ============================================

    async function initFaceDetection() {
        const loaded = await FaceDetectionModule.loadModels();
        if (!loaded) {
            updateCheck("face", false, "Models failed to load");
            return;
        }

        FaceDetectionModule.startDetection(videoEl, (result) => {
            if (result.face_detected && result.face_count === 1) {
                if (result.position === "centered") {
                    updateCheck("face", true, "Well positioned");
                    faceGuideEl.classList.add("detected");
                    checkState.face = true;
                } else {
                    updateCheck("face", true, "Detected - adjust position");
                    faceGuideEl.classList.remove("detected");
                    checkState.face = true;
                }
            } else {
                updateCheck("face", false, result.face_count === 0 ? "No face" : "Multiple faces");
                faceGuideEl.classList.remove("detected");
                checkState.face = false;
            }
            faceInstructionEl.textContent = result.instruction;
            evaluateAllChecks();
        }, 600);
    }

    // ============================================
    // Brightness Check
    // ============================================

    function startBrightnessCheck() {
        brightnessCheckInterval = setInterval(() => {
            if (!videoEl.videoWidth) return;

            const brightness = FaceDetectionModule.checkBrightness(videoEl);
            brightnessLevelEl.style.width = brightness.value + "%";
            brightnessTextEl.textContent = brightness.label;

            if (brightness.ok) {
                brightnessLevelEl.style.background = "linear-gradient(90deg, #00ba7c, #1d9bf0)";
                updateCheck("brightness", true, brightness.label);
                checkState.brightness = true;
            } else {
                brightnessLevelEl.style.background = brightness.value < 25 ? "#f4212e" : "#ffad1f";
                updateCheck("brightness", false, brightness.label);
                checkState.brightness = false;
            }
            evaluateAllChecks();
        }, 2000);
    }

    // ============================================
    // Microphone
    // ============================================

    function initMicrophone() {
        const stream = CameraModule.getStream();
        if (!stream) return;

        const micInitialized = MicrophoneModule.init(stream);
        if (micInitialized) {
            updateCheck("mic", true, "Working");
            checkState.microphone = true;
            evaluateAllChecks();
        }
        MicrophoneModule.startMonitoring((level, isWorking) => {
            micLevelEl.style.width = level + "%";
        });
    }

    // ============================================
    // Speaker
    // ============================================

    function initSpeaker() {
        const btn = document.getElementById("btnTestSpeaker");
        btn.addEventListener("click", async () => {
            btn.textContent = "🔊 Playing...";
            btn.disabled = true;
            await SpeakerModule.test();
            btn.textContent = "🔊 Test Speaker ✓";
            btn.disabled = false;
            updateCheck("speaker", true, "Working");
            checkState.speaker = true;
            evaluateAllChecks();
        });
    }

    // ============================================
    // Practice Recording
    // ============================================

    function initRecording() {
        const btnStart = document.getElementById("btnStartRecording");
        const btnStop = document.getElementById("btnStopRecording");
        const btnRetry = document.getElementById("btnRetryRecording");
        const btnAccept = document.getElementById("btnAcceptRecording");

        btnStart.addEventListener("click", () => {
            const stream = CameraModule.getStream();
            if (!stream) return;

            RecordingModule.start(stream);
            btnStart.disabled = true;
            btnStop.disabled = false;
        });

        btnStop.addEventListener("click", async () => {
            const blob = await RecordingModule.stop();
            btnStart.disabled = false;
            btnStop.disabled = true;

            if (blob) {
                const url = URL.createObjectURL(blob);
                practicePlayback.src = url;
                playbackSection.classList.remove("hidden");
            }
        });

        btnRetry.addEventListener("click", () => {
            playbackSection.classList.add("hidden");
            practicePlayback.src = "";
        });

        btnAccept.addEventListener("click", async () => {
            updateCheck("recording", true, "Completed");
            checkState.recording = true;
            evaluateAllChecks();

            // Upload practice recording - commented out, not saving video
            // const blob = RecordingModule.getBlob();
            // if (blob && interviewId) {
            //     try {
            //         await UploadModule.uploadPracticeRecording(interviewId, blob);
            //     } catch (err) {
            //         console.error("Upload failed:", err);
            //     }
            // }
        });
    }

    // ============================================
    // Tab Detection
    // ============================================

    function initTabDetection() {
        TabDetectionModule.init(({ hidden }) => {
            const tabStatusEl = document.getElementById("tabStatus");
            if (tabStatusEl) {
                // During system check, just show warning
            }
        });
    }

    // ============================================
    // UI Helpers
    // ============================================

    function updateCheck(name, passed, statusText) {
        const checkEl = document.getElementById(`check${capitalize(name)}`);
        const statusEl = document.getElementById(`${name}StatusText`);

        if (checkEl) {
            checkEl.classList.remove("passed", "failed");
            checkEl.classList.add(passed ? "passed" : "failed");
            checkEl.querySelector(".check-icon").textContent = passed ? "✅" : "❌";
        }
        if (statusEl) {
            statusEl.textContent = statusText;
        }
    }

    function capitalize(str) {
        return str.charAt(0).toUpperCase() + str.slice(1);
    }

    function evaluateAllChecks() {
        const allPassed = Object.values(checkState).every(v => v === true);

        if (allPassed) {
            btnContinue.disabled = false;
            continueMessage.textContent = "All checks passed! You can start the interview.";
            continueMessage.style.color = "#00ba7c";
        } else {
            btnContinue.disabled = true;
            const remaining = Object.entries(checkState)
                .filter(([_, v]) => !v)
                .map(([k]) => k);
            continueMessage.textContent = `Remaining: ${remaining.join(", ")}`;
            continueMessage.style.color = "#71767b";
        }
    }

    // ============================================
    // Continue to Interview
    // ============================================

    btnContinue.addEventListener("click", async () => {
        // Save system check results
        try {
            await UploadModule.submitSystemCheck({
                interview_id: parseInt(interviewId),
                camera_working: checkState.camera,
                microphone_working: checkState.microphone,
                speaker_working: checkState.speaker,
                face_detected: checkState.face,
                brightness_ok: checkState.brightness,
                practice_recording_done: checkState.recording
            });
        } catch (err) {
            console.error("Failed to save system check:", err);
        }

        // Cleanup
        FaceDetectionModule.stopDetection();
        MicrophoneModule.stopMonitoring();
        clearInterval(brightnessCheckInterval);

        // Navigate to interview page
        window.location.href = `/interview/start?interview_id=${interviewId}`;
    });

    // ============================================
    // Start
    // ============================================

    window.addEventListener("DOMContentLoaded", init);
})();
