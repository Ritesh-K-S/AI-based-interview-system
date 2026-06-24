/**
 * Recording Module
 * Handles media recording for practice and answers.
 */
const RecordingModule = (() => {
    let mediaRecorder = null;
    let recordedChunks = [];
    let recordingBlob = null;
    let isRecording = false;

    function start(stream, options = {}) {
        recordedChunks = [];
        recordingBlob = null;

        // Use the original stream directly - audio tracks are not consumed by mic module
        // (mic module uses cloned tracks)
        console.log(`[Recording] Starting. Video tracks: ${stream.getVideoTracks().length}, Audio tracks: ${stream.getAudioTracks().length}`);
        stream.getAudioTracks().forEach((t, i) => {
            t.enabled = true;
            console.log(`[Recording] Audio track ${i}: enabled=${t.enabled}, muted=${t.muted}, readyState=${t.readyState}`);
        });

        // Pick best supported MIME with audio codec
        let mimeType = "video/webm";
        for (const candidate of [
            "video/webm;codecs=vp8,opus",
            "video/webm;codecs=vp9,opus",
            "video/webm;codecs=h264,opus",
            "video/webm",
        ]) {
            if (MediaRecorder.isTypeSupported(candidate)) {
                mimeType = candidate;
                break;
            }
        }
        console.log(`[Recording] Using mimeType: ${mimeType}`);

        mediaRecorder = new MediaRecorder(stream, {
            mimeType,
            videoBitsPerSecond: options.videoBitrate || 1500000,
            audioBitsPerSecond: 128000,
        });

        mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                recordedChunks.push(event.data);
            }
        };

        mediaRecorder.onstop = () => {
            recordingBlob = new Blob(recordedChunks, { type: mimeType });
            isRecording = false;
        };

        mediaRecorder.start(1000);
        isRecording = true;
    }

    function stop() {
        return new Promise((resolve) => {
            if (!mediaRecorder || mediaRecorder.state === "inactive") {
                resolve(null);
                return;
            }

            mediaRecorder.onstop = () => {
                const mimeType = mediaRecorder.mimeType;
                recordingBlob = new Blob(recordedChunks, { type: mimeType });
                isRecording = false;
                resolve(recordingBlob);
            };

            mediaRecorder.stop();
        });
    }

    function getBlob() {
        return recordingBlob;
    }

    function getIsRecording() {
        return isRecording;
    }

    function getObjectUrl() {
        if (!recordingBlob) return null;
        return URL.createObjectURL(recordingBlob);
    }

    return { start, stop, getBlob, getIsRecording, getObjectUrl };
})();

/**
 * Audio Recording Module (for interview answers - audio only)
 */
const AudioRecordingModule = (() => {
    let mediaRecorder = null;
    let recordedChunks = [];
    let recordingBlob = null;
    let isRecording = false;
    let startTime = null;

    function start(stream) {
        recordedChunks = [];
        recordingBlob = null;

        const audioStream = new MediaStream(stream.getAudioTracks());

        const mimeType = MediaRecorder.isTypeSupported("audio/webm;codecs=opus")
            ? "audio/webm;codecs=opus"
            : "audio/webm";

        mediaRecorder = new MediaRecorder(audioStream, { mimeType });

        mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                recordedChunks.push(event.data);
            }
        };

        mediaRecorder.start(1000);
        isRecording = true;
        startTime = Date.now();
    }

    function stop() {
        return new Promise((resolve) => {
            if (!mediaRecorder || mediaRecorder.state === "inactive") {
                resolve(null);
                return;
            }

            mediaRecorder.onstop = () => {
                const mimeType = mediaRecorder.mimeType;
                recordingBlob = new Blob(recordedChunks, { type: mimeType });
                isRecording = false;
                resolve({
                    blob: recordingBlob,
                    duration: Math.round((Date.now() - startTime) / 1000)
                });
            };

            mediaRecorder.stop();
        });
    }

    function getBlob() {
        return recordingBlob;
    }

    function getIsRecording() {
        return isRecording;
    }

    function getDuration() {
        if (!startTime) return 0;
        return Math.round((Date.now() - startTime) / 1000);
    }

    return { start, stop, getBlob, getIsRecording, getDuration };
})();
