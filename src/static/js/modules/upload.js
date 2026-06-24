/**
 * Upload Module
 * Handles file uploads to the backend API.
 */
const UploadModule = (() => {
    const API_BASE = "/api";

    async function submitSystemCheck(data) {
        const response = await fetch(`${API_BASE}/system-check/save-results`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });

        if (!response.ok) throw new Error("Submit failed");
        return await response.json();
    }

    return {
        submitSystemCheck
    };
})();
