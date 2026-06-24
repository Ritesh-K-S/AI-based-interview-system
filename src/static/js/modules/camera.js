/**
 * Camera Module
 * Handles camera initialization and stream management.
 */
const CameraModule = (() => {
    let stream = null;
    let videoElement = null;

    async function init(videoEl) {
        videoElement = videoEl;
        try {
            stream = await navigator.mediaDevices.getUserMedia({
                video: {
                    width: { ideal: 1280 },
                    height: { ideal: 720 },
                    facingMode: "user"
                },
                audio: {
                    echoCancellation: true,
                    noiseSuppression: true,
                    autoGainControl: true
                }
            });

            videoElement.srcObject = stream;

            // Debug: log track info
            const vt = stream.getVideoTracks();
            const at = stream.getAudioTracks();
            console.log(`[Camera] Video tracks: ${vt.length}, Audio tracks: ${at.length}`);
            at.forEach((t, i) => {
                console.log(`[Camera] Audio track ${i}: enabled=${t.enabled}, muted=${t.muted}, readyState=${t.readyState}, label=${t.label}`);
            });

            return { success: true, stream };
        } catch (err) {
            console.error("Camera init failed:", err);
            return { success: false, error: err.message };
        }
    }

    function getStream() {
        return stream;
    }

    function getVideoElement() {
        return videoElement;
    }

    function captureFrame() {
        if (!videoElement || !stream) return null;

        const canvas = document.createElement("canvas");
        canvas.width = videoElement.videoWidth || 640;
        canvas.height = videoElement.videoHeight || 480;
        const ctx = canvas.getContext("2d");
        ctx.drawImage(videoElement, 0, 0, canvas.width, canvas.height);
        return canvas;
    }

    function captureFrameAsBase64(format = "image/jpeg", quality = 0.7) {
        const canvas = captureFrame();
        if (!canvas) return null;
        return canvas.toDataURL(format, quality).split(",")[1];
    }

    function stop() {
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
            stream = null;
        }
        if (videoElement) {
            videoElement.srcObject = null;
        }
    }

    return { init, getStream, getVideoElement, captureFrame, captureFrameAsBase64, stop };
})();
