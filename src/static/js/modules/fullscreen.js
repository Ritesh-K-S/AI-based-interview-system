/**
 * Fullscreen Anti-Cheat Module
 * Forces the interview to run in full-screen mode.
 * Detects exits and reports them as violations.
 */
var FullscreenModule = (function () {
    var warningEl = null;
    var onExitCallback = null;
    var isActive = false;
    var exitCount = 0;
    var lastExitTime = 0;

    function init(warningElementId, onExit) {
        warningEl = document.getElementById(warningElementId);
        onExitCallback = onExit;

        document.addEventListener("fullscreenchange", handleFullscreenChange);
        document.addEventListener("webkitfullscreenchange", handleFullscreenChange);
        document.addEventListener("mozfullscreenchange", handleFullscreenChange);
        document.addEventListener("MSFullscreenChange", handleFullscreenChange);

        // Re-enter fullscreen button
        var btnReenter = document.getElementById("btnReenterFullscreen");
        if (btnReenter) {
            btnReenter.addEventListener("click", function () {
                enterFullscreen();
            });
        }

        // Prevent Escape key from exiting fullscreen without warning
        document.addEventListener("keydown", function(e) {
            if (e.key === "Escape" && isActive) {
                e.preventDefault();
                e.stopPropagation();
            }
        });
    }

    function enterFullscreen() {
        var elem = document.documentElement;

        if (elem.requestFullscreen) {
            elem.requestFullscreen();
        } else if (elem.webkitRequestFullscreen) {
            elem.webkitRequestFullscreen();
        } else if (elem.mozRequestFullScreen) {
            elem.mozRequestFullScreen();
        } else if (elem.msRequestFullscreen) {
            elem.msRequestFullscreen();
        }

        isActive = true;
    }

    function handleFullscreenChange() {
        var isFullscreen = !!(
            document.fullscreenElement ||
            document.webkitFullscreenElement ||
            document.mozFullScreenElement ||
            document.msFullscreenElement
        );

        if (!isFullscreen && isActive) {
            // Debounce: ignore if fired within 2s of last exit (prevents double with tab switch)
            var now = Date.now();
            if (now - lastExitTime < 2000) return;
            lastExitTime = now;
            exitCount++;
            showWarning();
            if (onExitCallback) {
                onExitCallback();
            }
        } else if (isFullscreen) {
            hideWarning();
        }
    }

    function showWarning() {
        if (warningEl) {
            warningEl.classList.remove("hidden");
        }
    }

    function hideWarning() {
        if (warningEl) {
            warningEl.classList.add("hidden");
        }
    }

    function isInFullscreen() {
        return !!(
            document.fullscreenElement ||
            document.webkitFullscreenElement ||
            document.mozFullScreenElement ||
            document.msFullscreenElement
        );
    }

    function getExitCount() {
        return exitCount;
    }

    function deactivate() {
        isActive = false;
        hideWarning();
    }

    return {
        init: init,
        enterFullscreen: enterFullscreen,
        isInFullscreen: isInFullscreen,
        getExitCount: getExitCount,
        deactivate: deactivate
    };
})();
