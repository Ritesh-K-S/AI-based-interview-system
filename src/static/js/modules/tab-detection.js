/**
 * Tab Detection Module
 * Tracks tab visibility changes. Only fires ONE event per away-and-back cycle.
 */
const TabDetectionModule = (() => {
    let switchCount = 0;
    let isHidden = false;
    let hasFiredForCurrentCycle = false;
    let callback = null;
    let lastFireTime = 0;

    function init(onSwitch) {
        callback = onSwitch;

        document.addEventListener("visibilitychange", () => {
            if (document.hidden && !isHidden) {
                isHidden = true;
                // Debounce: skip if fullscreen exit just fired (within 2s)
                var now = Date.now();
                if (!hasFiredForCurrentCycle && (now - lastFireTime > 2000)) {
                    hasFiredForCurrentCycle = true;
                    lastFireTime = now;
                    switchCount++;
                    if (callback) callback({ hidden: true, count: switchCount });
                }
            } else if (!document.hidden && isHidden) {
                isHidden = false;
                hasFiredForCurrentCycle = false;
            }
        });

        window.addEventListener("blur", () => {
            if (!isHidden) {
                isHidden = true;
                var now = Date.now();
                if (!hasFiredForCurrentCycle && (now - lastFireTime > 2000)) {
                    hasFiredForCurrentCycle = true;
                    lastFireTime = now;
                    switchCount++;
                    if (callback) callback({ hidden: true, count: switchCount });
                }
            }
        });

        window.addEventListener("focus", () => {
            if (isHidden) {
                isHidden = false;
                hasFiredForCurrentCycle = false;
            }
        });
    }

    function getSwitchCount() { return switchCount; }
    function getIsHidden() { return isHidden; }

    return { init, getSwitchCount, getIsHidden };
})();
