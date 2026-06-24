/**
 * Speaker Module
 * Handles speaker testing with audio playback.
 */
const SpeakerModule = (() => {
    let tested = false;

    function test() {
        return new Promise((resolve) => {
            const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            // Must resume for autoplay policy
            audioCtx.resume().then(() => {
                const oscillator = audioCtx.createOscillator();
                const gainNode = audioCtx.createGain();

                oscillator.connect(gainNode);
                gainNode.connect(audioCtx.destination);

                // Play two beeps: 440Hz and 880Hz
                oscillator.type = "sine";
                oscillator.frequency.setValueAtTime(440, audioCtx.currentTime);
                oscillator.frequency.setValueAtTime(880, audioCtx.currentTime + 0.3);
                gainNode.gain.setValueAtTime(0.5, audioCtx.currentTime);
                gainNode.gain.setValueAtTime(0.5, audioCtx.currentTime + 0.3);
                gainNode.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + 0.6);

                oscillator.start(audioCtx.currentTime);
                oscillator.stop(audioCtx.currentTime + 0.7);

                oscillator.onended = () => {
                    tested = true;
                    audioCtx.close();
                    resolve(true);
                };
            });
        });
    }

    function isTested() {
        return tested;
    }

    return { test, isTested };
})();
