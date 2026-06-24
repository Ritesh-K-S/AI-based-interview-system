/**
 * Face Detection Module
 * Sends frames to Python backend (MediaPipe) for accurate face detection.
 * Only sends a frame every ~1.5s to keep it fast.
 */
const FaceDetectionModule = (() => {
    const API_URL = "/api/system-check/detect-face";
    let detectionInterval = null;
    let lastResult = null;
    let detecting = false;

    async function loadModels() {
        // No client-side models needed - backend handles detection
        return true;
    }

    function startDetection(videoElement, callback, interval = 1500) {
        detectionInterval = setInterval(async () => {
            if (detecting) return;
            if (videoElement.paused || videoElement.ended || !videoElement.videoWidth) return;

            detecting = true;
            try {
                const canvas = document.createElement("canvas");
                canvas.width = videoElement.videoWidth;
                canvas.height = videoElement.videoHeight;
                const ctx = canvas.getContext("2d");
                ctx.drawImage(videoElement, 0, 0);
                const dataUrl = canvas.toDataURL("image/jpeg", 0.7);
                const base64 = dataUrl.split(",")[1];

                const response = await fetch(API_URL, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ image: base64 }),
                });

                if (response.ok) {
                    const result = await response.json();
                    lastResult = result;
                    if (callback) callback(result);
                }
            } catch (err) {
                // Network error - skip this frame
            }
            detecting = false;
        }, interval);
    }

    function checkBrightness(videoElement) {
        const canvas = document.createElement("canvas");
        canvas.width = videoElement.videoWidth || 640;
        canvas.height = videoElement.videoHeight || 480;
        const ctx = canvas.getContext("2d");
        ctx.drawImage(videoElement, 0, 0, canvas.width, canvas.height);

        const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
        const data = imageData.data;

        let totalBrightness = 0;
        for (let i = 0; i < data.length; i += 16) {
            totalBrightness += data[i] * 0.299 + data[i + 1] * 0.587 + data[i + 2] * 0.114;
        }

        const sampledPixels = data.length / 16;
        const avgBrightness = totalBrightness / sampledPixels;
        const normalizedBrightness = (avgBrightness / 255) * 100;

        return {
            value: normalizedBrightness,
            ok: normalizedBrightness > 20 && normalizedBrightness < 85,
            label:
                normalizedBrightness < 20
                    ? "Too Dark"
                    : normalizedBrightness > 85
                    ? "Too Bright"
                    : "Good",
        };
    }

    function stopDetection() {
        if (detectionInterval) {
            clearInterval(detectionInterval);
            detectionInterval = null;
        }
    }

    function getLastResult() {
        return lastResult;
    }

    return { loadModels, startDetection, stopDetection, checkBrightness, getLastResult };
})();
