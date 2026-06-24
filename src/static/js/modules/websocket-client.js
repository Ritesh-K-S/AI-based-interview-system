/**
 * WebSocket Client Module
 * Handles real-time communication with the backend during interviews.
 */
const WebSocketClient = (() => {
    let ws = null;
    let interviewId = null;
    let reconnectAttempts = 0;
    const MAX_RECONNECT = 5;
    let messageHandlers = {};

    function connect(intId) {
        interviewId = intId;
        const wsUrl = `${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//${window.location.host}/ws/interview/${interviewId}`;

        ws = new WebSocket(wsUrl);

        ws.onopen = () => {
            console.log("WebSocket connected");
            reconnectAttempts = 0;
            if (messageHandlers.onConnect) {
                messageHandlers.onConnect();
            }
        };

        ws.onmessage = (event) => {
            const message = JSON.parse(event.data);
            handleMessage(message);
        };

        ws.onclose = () => {
            console.log("WebSocket disconnected");
            if (reconnectAttempts < MAX_RECONNECT) {
                reconnectAttempts++;
                setTimeout(() => connect(interviewId), 2000 * reconnectAttempts);
            }
            if (messageHandlers.onDisconnect) {
                messageHandlers.onDisconnect();
            }
        };

        ws.onerror = (err) => {
            console.error("WebSocket error:", err);
        };
    }

    function handleMessage(message) {
        const type = message.type;
        if (messageHandlers[type]) {
            messageHandlers[type](message.data || message);
        }
    }

    function on(type, handler) {
        messageHandlers[type] = handler;
    }

    function send(type, data = {}) {
        if (!ws || ws.readyState !== WebSocket.OPEN) {
            console.error("WebSocket not connected");
            return;
        }
        ws.send(JSON.stringify({ type, ...data }));
    }

    function sendFrame(frameBase64) {
        send("frame", { data: frameBase64 });
    }

    function sendTabSwitch(hidden) {
        send("tab_switch", { hidden });
    }

    function sendStartInterview() {
        send("start_interview");
    }

    function sendNextQuestion(previousAnswer = null) {
        send("next_question", { previous_answer: previousAnswer });
    }

    function sendAudio(audioBase64, questionIndex) {
        send("audio", { data: audioBase64, question_index: questionIndex });
    }

    function disconnect() {
        if (ws) {
            ws.close();
            ws = null;
        }
    }

    function isConnected() {
        return ws && ws.readyState === WebSocket.OPEN;
    }

    return {
        connect, on, send, sendFrame, sendTabSwitch,
        sendStartInterview, sendNextQuestion, sendAudio,
        disconnect, isConnected
    };
})();
