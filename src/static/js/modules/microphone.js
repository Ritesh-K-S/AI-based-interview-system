/**
 * Microphone Module
 * Handles microphone level detection and audio analysis.
 * AudioContext is created lazily on first user click to satisfy Chrome's autoplay policy.
 */
const MicrophoneModule = (() => {
    let audioContext = null;
    let analyser = null;
    let source = null;
    let animationId = null;
    let isWorking = false;
    let _stream = null;
    let _callback = null;
    let _started = false;

    function init(stream) {
        _stream = stream;
        const audioTracks = stream.getAudioTracks();
        console.log(`[Mic] init called. Audio tracks: ${audioTracks.length}`);
        if (audioTracks.length === 0) {
            console.error("[Mic] No audio tracks in stream!");
            return false;
        }
        isWorking = true;
        return true;
    }

    function _createAudioContext() {
        if (audioContext) return;
        if (!_stream) return;

        try {
            audioContext = new (window.AudioContext || window.webkitAudioContext)();
            console.log(`[Mic] AudioContext created, state: ${audioContext.state}`);

            // Use a cloned audio track so we don't interfere with recording
            const audioTrack = _stream.getAudioTracks()[0].clone();
            const audioOnlyStream = new MediaStream([audioTrack]);
            source = audioContext.createMediaStreamSource(audioOnlyStream);
            analyser = audioContext.createAnalyser();
            analyser.fftSize = 1024;
            analyser.smoothingTimeConstant = 0.4;
            source.connect(analyser);

            audioContext.resume().then(() => {
                console.log(`[Mic] AudioContext resumed, state: ${audioContext.state}`);
            });

            // Start the monitoring loop if we have a callback
            if (_callback && !_started) {
                _startLoop();
            }
        } catch (err) {
            console.error("[Mic] AudioContext creation failed:", err);
        }
    }

    function startMonitoring(callback) {
        _callback = callback;

        // Try creating AudioContext now (might work if page already had user gesture)
        _createAudioContext();

        // Also set up listener for first user click to create/resume AudioContext
        const onGesture = () => {
            _createAudioContext();
            if (audioContext && audioContext.state === "suspended") {
                audioContext.resume().then(() => {
                    console.log(`[Mic] AudioContext resumed via gesture, state: ${audioContext.state}`);
                });
            }
            document.removeEventListener("click", onGesture);
            document.removeEventListener("keydown", onGesture);
        };
        document.addEventListener("click", onGesture);
        document.addEventListener("keydown", onGesture);
    }

    function _startLoop() {
        if (_started) return;
        _started = true;

        const dataArray = new Uint8Array(analyser.frequencyBinCount);

        function update() {
            if (audioContext && audioContext.state === "running" && analyser) {
                analyser.getByteTimeDomainData(dataArray);
                let sum = 0;
                for (let i = 0; i < dataArray.length; i++) {
                    const val = (dataArray[i] - 128) / 128;
                    sum += val * val;
                }
                const rms = Math.sqrt(sum / dataArray.length);
                const normalizedLevel = Math.min(rms * 500, 100);

                if (_callback) {
                    _callback(normalizedLevel, isWorking);
                }
            }
            animationId = requestAnimationFrame(update);
        }
        update();
    }

    function stopMonitoring() {
        if (animationId) {
            cancelAnimationFrame(animationId);
            animationId = null;
        }
        _started = false;
    }

    function getIsWorking() {
        return isWorking;
    }

    function cleanup() {
        stopMonitoring();
        if (audioContext) {
            audioContext.close();
            audioContext = null;
        }
    }

    return { init, startMonitoring, stopMonitoring, getIsWorking, cleanup };
})();
