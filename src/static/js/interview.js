/**
 * Interview Page Controller
 * Flow: AI asks question (with audio) -> auto-listen -> silence detection -> submit -> evaluate -> next question
 * Supports: fullscreen anti-cheat, resume, pre-generated questions with follow-ups
 */
(function () {
    // State
    let interviewId = null;
    let currentQuestionIndex = 1;
    let totalQuestions = 5;
    let isListening = false;
    let isProcessing = false;
    let interviewStartTime = null;
    let timerInterval = null;
    let proctoringInterval = null;
    let silenceTimeout = 3; // seconds, overridden by backend config
    let answerTimeLimit = 120;
    let silenceTimer = null;
    let audioContext = null;
    let analyser = null;
    let currentAudio = null;
    let isResuming = false;
    let isWelcomePlaying = false;
    let pendingQuestionData = null;
    let interviewEnded = false;
    let lastViolationTime = 0;

    // DOM Elements
    const videoEl = document.getElementById("interviewVideo");
    const questionText = document.getElementById("questionText");
    const questionCounter = document.getElementById("questionCounter");
    const timerEl = document.getElementById("timer");
    const speakingIndicator = document.getElementById("speakingIndicator");

    // Buttons
    const btnSubmitAnswer = document.getElementById("btnSubmitAnswer");

    // Status elements
    const listeningStatus = document.getElementById("listeningStatus");
    const processingStatus = document.getElementById("processingStatus");

    // ============================================
    // Initialization
    // ============================================

    async function init() {
        const params = new URLSearchParams(window.location.search);
        interviewId = params.get("interview_id");

        if (!interviewId) {
            alert("No interview ID found. Redirecting to system check.");
            window.location.href = "/interview/system-check";
            return;
        }

        // Check if this is a resume
        isResuming = params.get("resume") === "true";

        await initCamera();

        // Show fullscreen overlay - user must click to enter fullscreen (browser requirement)
        var overlay = document.getElementById("fullscreenOverlay");
        document.getElementById("btnEnterFullscreen").addEventListener("click", function() {
            overlay.classList.add("hidden");
            FullscreenModule.init("fullscreenWarning", function () {
                var now = Date.now();
                if (now - lastViolationTime < 2000) return;
                lastViolationTime = now;
                WebSocketClient.send("fullscreen_exit", { hidden: true });
            });
            FullscreenModule.enterFullscreen();
            // Start interview flow after entering fullscreen
            initWebSocket();
            initTabDetection();
            initControls();
            initViolationPopup();
        });
    }

    async function initCamera() {
        const result = await CameraModule.init(videoEl);
        if (!result.success) {
            alert("Camera access required for the interview.");
        }
    }

    // ============================================
    // WebSocket Communication
    // ============================================

    function initWebSocket() {
        WebSocketClient.on("onConnect", () => {
            console.log("[Interview] Connected to server");
            startInterviewFlow();
        });

        WebSocketClient.on("config", handleConfig);
        WebSocketClient.on("welcome", handleWelcome);
        WebSocketClient.on("question", handleQuestion);
        WebSocketClient.on("proctoring_result", handleProctoringResult);
        WebSocketClient.on("violation_warning", handleViolationWarning);
        WebSocketClient.on("interview_complete", handleCompletion);
        WebSocketClient.on("closing", handleClosing);
        WebSocketClient.on("resumed", handleResumed);
        WebSocketClient.on("error", handleError);

        WebSocketClient.connect(interviewId);
    }

    function startInterviewFlow() {
        if (interviewEnded) return;
        interviewStartTime = Date.now();
        startTimer();
        startProctoring();
        WebSocketClient.sendStartInterview();
    }

    // ============================================
    // Config from backend
    // ============================================

    function handleConfig(data) {
        silenceTimeout = data.silence_timeout || 3;
        answerTimeLimit = data.answer_time_limit || 120;
        totalQuestions = data.total_questions || totalQuestions;
        console.log("[Interview] Config received: silence=" + silenceTimeout + "s, timeLimit=" + answerTimeLimit + "s");
    }

    function handleResumed(data) {
        console.log("[Interview] Resuming from question " + data.current_question_index);
        totalQuestions = data.total_questions || totalQuestions;
        currentQuestionIndex = data.current_question_index || 1;
        questionCounter.textContent = "Q " + currentQuestionIndex + "/" + totalQuestions;
    }

    // ============================================
    // Welcome Message
    // ============================================

    function handleWelcome(data) {
        isWelcomePlaying = true;
        questionText.textContent = data.welcome_text;
        questionText.style.color = "";

        // Play welcome audio
        if (data.audio_url) {
            speakingIndicator.classList.remove("hidden");
            currentAudio = new Audio(data.audio_url);

            currentAudio.play().catch(function(err) {
                console.error("[Interview] Welcome audio play failed:", err);
                speakingIndicator.classList.add("hidden");
                isWelcomePlaying = false;
                // Process pending question if any
                if (pendingQuestionData) {
                    var qData = pendingQuestionData;
                    pendingQuestionData = null;
                    handleQuestion(qData);
                }
            });

            currentAudio.onended = function() {
                speakingIndicator.classList.add("hidden");
                currentAudio = null;
                isWelcomePlaying = false;
                // Process pending question if any
                if (pendingQuestionData) {
                    var qData = pendingQuestionData;
                    pendingQuestionData = null;
                    handleQuestion(qData);
                }
            };
        } else {
            isWelcomePlaying = false;
        }
    }

    // ============================================
    // Question Handling
    // ============================================

    function handleQuestion(data) {
        // Ignore if interview ended
        if (interviewEnded) return;

        // Reset processing state since new question arrived
        isProcessing = false;

        // If welcome is still playing, queue the question
        if (isWelcomePlaying) {
            pendingQuestionData = data;
            return;
        }

        currentQuestionIndex = data.question_index || 1;
        totalQuestions = data.total_questions || totalQuestions;
        questionText.textContent = data.question_text;
        questionText.style.color = "";
        questionCounter.textContent = "Q " + currentQuestionIndex + "/" + totalQuestions;

        // Reset UI
        showStatus("asking");
        btnSubmitAnswer.classList.add("hidden");

        // Play question audio, then auto-start listening
        if (data.audio_url) {
            playQuestionAudio(data.audio_url);
        } else {
            // No audio, start listening immediately
            startListening();
        }
    }

    function playQuestionAudio(url) {
        // Stop any currently playing audio
        if (currentAudio) {
            currentAudio.pause();
            currentAudio = null;
        }

        speakingIndicator.classList.remove("hidden");
        currentAudio = new Audio(url);

        currentAudio.play().catch(function(err) {
            console.error("[Interview] Audio play failed:", err);
            speakingIndicator.classList.add("hidden");
            startListening();
        });

        currentAudio.onended = function() {
            speakingIndicator.classList.add("hidden");
            currentAudio = null;
            // Auto-start listening after question audio ends
            startListening();
        };
    }

    // ============================================
    // Listening Mode with Silence Detection
    // ============================================

    function startListening() {
        if (isListening || isProcessing) return;

        isListening = true;
        showStatus("listening");
        btnSubmitAnswer.classList.remove("hidden");

        // Start audio recording
        const stream = CameraModule.getStream();
        if (!stream) return;

        AudioRecordingModule.start(stream);

        // Set up silence detection
        setupSilenceDetection(stream);
    }

    function setupSilenceDetection(stream) {
        if (audioContext) {
            audioContext.close();
        }

        audioContext = new (window.AudioContext || window.webkitAudioContext)();
        if (audioContext.state === "suspended") {
            audioContext.resume();
        }

        var audioTrack = stream.getAudioTracks()[0];
        if (!audioTrack) return;

        var audioOnlyStream = new MediaStream([audioTrack.clone()]);
        var source = audioContext.createMediaStreamSource(audioOnlyStream);
        analyser = audioContext.createAnalyser();
        analyser.fftSize = 512;
        analyser.smoothingTimeConstant = 0.3;
        source.connect(analyser);

        var dataArray = new Uint8Array(analyser.frequencyBinCount);
        var wasSpeaking = false;
        var silenceStart = null;

        function checkAudio() {
            if (!isListening) return;

            analyser.getByteTimeDomainData(dataArray);
            var sum = 0;
            for (var i = 0; i < dataArray.length; i++) {
                var val = (dataArray[i] - 128) / 128;
                sum += val * val;
            }
            var rms = Math.sqrt(sum / dataArray.length);
            var isSpeaking = rms > 0.02;

            if (isSpeaking) {
                wasSpeaking = true;
                silenceStart = null;
                clearSilenceTimer();
            } else if (wasSpeaking && !silenceStart) {
                // User stopped speaking, start silence countdown
                silenceStart = Date.now();
                startSilenceCountdown();
            }

            requestAnimationFrame(checkAudio);
        }

        checkAudio();
    }

    function startSilenceCountdown() {
        clearSilenceTimer();
        silenceTimer = setTimeout(function() {
            if (isListening) {
                console.log("[Interview] Silence detected for " + silenceTimeout + "s, auto-submitting");
                submitAnswer();
            }
        }, silenceTimeout * 1000);
    }

    function clearSilenceTimer() {
        if (silenceTimer) {
            clearTimeout(silenceTimer);
            silenceTimer = null;
        }
    }

    // ============================================
    // Answer Submission
    // ============================================

    async function submitAnswer() {
        if (!isListening) return;

        isListening = false;
        isProcessing = true;
        clearSilenceTimer();
        showStatus("processing");
        btnSubmitAnswer.classList.add("hidden");

        // Stop recording
        var result = await AudioRecordingModule.stop();

        // Clean up audio context
        if (audioContext) {
            audioContext.close();
            audioContext = null;
        }

        if (result && result.blob) {
            // Send audio to backend
            var reader = new FileReader();
            reader.onload = function() {
                var base64 = reader.result.split(",")[1];
                WebSocketClient.sendAudio(base64, currentQuestionIndex);
            };
            reader.readAsDataURL(result.blob);
        } else {
            // No audio captured
            isProcessing = false;
        }
    }

    // ============================================
    // Controls
    // ============================================

    function initControls() {
        btnSubmitAnswer.addEventListener("click", function() {
            submitAnswer();
        });
    }

    // ============================================
    // Status Display
    // ============================================

    function showStatus(status) {
        if (listeningStatus) {
            listeningStatus.classList.toggle("hidden", status !== "listening");
        }
        if (processingStatus) {
            processingStatus.classList.toggle("hidden", status !== "processing");
        }
    }

    // ============================================
    // Proctoring
    // ============================================

    function startProctoring() {
        proctoringInterval = setInterval(function() {
            var frameBase64 = CameraModule.captureFrameAsBase64();
            if (frameBase64) {
                WebSocketClient.sendFrame(frameBase64);
            }
        }, 2000);
    }

    function handleProctoringResult(data) {
        var statusEl = document.getElementById("proctoringStatus");
        var dot = statusEl.querySelector(".proctoring-dot");

        if (data.violations && data.violations.length > 0) {
            dot.classList.remove("green");
            dot.classList.add("red");
        } else {
            dot.classList.remove("red");
            dot.classList.add("green");
        }
    }

    function handleViolationWarning(data) {
        var totalWarnings = data.count || 0;

        // Update persistent warning badge
        var badge = document.getElementById("warningBadge");
        var countEl = document.getElementById("warningCount");
        badge.classList.remove("hidden");
        countEl.textContent = totalWarnings;

        // Show violation popup (only for tab switch, fullscreen has its own warning)
        var eventType = data.event || "violation";
        if (eventType === "tab_switch") {
            showViolationPopup("Tab Switch Detected", "You switched away from the interview tab. This has been recorded as a violation.");
        } else if (eventType === "fullscreen_exit") {
            // Fullscreen warning is already shown by FullscreenModule
            // Just update the count
        }
    }

    function showViolationPopup(title, message) {
        var popup = document.getElementById("violationPopup");
        document.getElementById("popupTitle").textContent = title;
        document.getElementById("popupMessage").textContent = message;
        popup.classList.remove("hidden");
    }

    function initViolationPopup() {
        document.getElementById("btnDismissViolation").addEventListener("click", function() {
            document.getElementById("violationPopup").classList.add("hidden");
        });
    }

    // ============================================
    // Tab Detection
    // ============================================

    function initTabDetection() {
        TabDetectionModule.init(function(state) {
            if (state.hidden && !interviewEnded) {
                // Debounce: skip if another violation was just sent (e.g. fullscreen exit)
                var now = Date.now();
                if (now - lastViolationTime < 2000) return;
                lastViolationTime = now;
                WebSocketClient.send("tab_switch", { hidden: true });
            }
        });
    }

    // ============================================
    // Interview End
    // ============================================

    function handleClosing(data) {
        interviewEnded = true;
        isProcessing = false;

        // Show closing message in the question area
        questionText.textContent = data.closing_text || "Thank you for completing the interview!";
        questionText.style.color = "";
        showStatus("asking");

        // Play closing audio, then show completion modal
        if (data.audio_url) {
            speakingIndicator.classList.remove("hidden");
            currentAudio = new Audio(data.audio_url);

            currentAudio.play().catch(function(err) {
                console.error("[Interview] Closing audio failed:", err);
                speakingIndicator.classList.add("hidden");
                handleCompletion();
            });

            currentAudio.onended = function() {
                speakingIndicator.classList.add("hidden");
                currentAudio = null;
                handleCompletion();
            };
        } else {
            handleCompletion();
        }
    }

    function handleCompletion() {
        interviewEnded = true;
        cleanup();

        // Show completion modal
        var modal = document.getElementById("completeModal");
        modal.classList.remove("hidden");

        // Hide warning badge
        var badge = document.getElementById("warningBadge");
        if (badge) badge.classList.add("hidden");

        // Auto close tab after 5 seconds
        setTimeout(function() {
            window.removeEventListener("beforeunload", beforeUnloadHandler);
            window.close();
        }, 5000);
    }

    function handleError(data) {
        var msg = data.message || data || "Something went wrong";
        console.error("[Interview] Error:", msg);
        questionText.textContent = "We encountered an issue. Please refresh the page and try again.";
        questionText.style.color = "#f4212e";
    }

    // ============================================
    // Timer
    // ============================================

    function startTimer() {
        timerInterval = setInterval(function() {
            var elapsed = Math.floor((Date.now() - interviewStartTime) / 1000);
            var minutes = Math.floor(elapsed / 60).toString().padStart(2, "0");
            var seconds = (elapsed % 60).toString().padStart(2, "0");
            timerEl.textContent = minutes + ":" + seconds;
        }, 1000);
    }

    // ============================================
    // Cleanup
    // ============================================

    function cleanup() {
        clearInterval(timerInterval);
        clearInterval(proctoringInterval);
        clearSilenceTimer();
        isListening = false;
        isProcessing = false;
        if (audioContext) {
            audioContext.close();
            audioContext = null;
        }
        if (currentAudio) {
            currentAudio.pause();
            currentAudio = null;
        }
        WebSocketClient.disconnect();
        FullscreenModule.deactivate();
    }

    function beforeUnloadHandler(e) {
        if (interviewEnded) return;
        e.preventDefault();
        e.returnValue = "Interview in progress. Are you sure you want to leave?";
    }

    window.addEventListener("beforeunload", beforeUnloadHandler);

    window.addEventListener("DOMContentLoaded", init);
})();
