function initVoiceRecognition() {
    const statusElement = document.getElementById('voice-status');
    
    // Configurar URL del WebSocket local
    const wsScheme = window.location.protocol === "https:" ? "wss" : "ws";
    const wsUrl = wsScheme + "://" + window.location.host + "/ws/voice/";
    
    if (statusElement) {
        statusElement.textContent = 'Conectando al motor de voz offline...';
    }

    const voiceSocket = new WebSocket(wsUrl);

    voiceSocket.onopen = function() {
        if (statusElement) {
            statusElement.textContent = 'Motor Offline Activo (Listo)';
        }
        console.log("WebSocket conectado con éxito al servidor local offline.");
    };

    voiceSocket.onmessage = function(e) {
        let data;
        try {
            data = JSON.parse(e.data);
        } catch (err) {
            return;
        }

        if (!data || !data.comando) return;
        const transcript = data.comando.toLowerCase().trim();
        console.log("Comando recibido en el Navegador: ", transcript);

        // Si la pantalla actual intercepta los comandos de voz
        if (window.customVoiceHandler) {
            window.customVoiceHandler(transcript);
        } else {
            // Lógica de navegación global por defecto
            const command = parseCommand(transcript);
            if (command) {
                const targetUrl = buildNavigationUrl(command);
                if (targetUrl) {
                    window.location.href = targetUrl;
                }
            }
        }
    };

    voiceSocket.onerror = function(err) {
        if (statusElement) {
            statusElement.textContent = 'Error en el motor offline.';
        }
        console.error("Error en WebSocket:", err);
    };

    voiceSocket.onclose = function() {
        if (statusElement) {
            statusElement.textContent = 'Motor offline desconectado. Reconectando...';
        }
        // Intentar reconexión automática en 3 segundos
        setTimeout(initVoiceRecognition, 3000);
    };
}

function parseCommand(text) {
    if (!text) return null;
    if (text.includes('tango')) return 'tango';
    if (text.includes('joropo')) return 'joropo';
    if (text.includes('volver')) return 'volver';
    if (text.includes('siguiente')) return 'siguiente';
    if (text.includes('home') || text.includes('inicio')) return 'home';
    return null;
}

function buildNavigationUrl(command) {
    const body = document.body;
    const currentDance = body.dataset.dance || '';
    const currentStage = body.dataset.stage || '';

    if (command === 'tango' || command === 'joropo') {
        return '/dance/' + command + '/principal/';
    }
    if (command === 'home') {
        return '/';
    }
    if (command === 'volver') {
        if (currentStage === 'principal') return '/';
        if (currentStage === 'fotos') return '/dance/' + currentDance + '/principal/';
        if (currentStage === 'video') return '/dance/' + currentDance + '/fotos/';
    }
    if (command === 'siguiente') {
        if (currentStage === 'principal') return '/dance/' + currentDance + '/fotos/';
        if (currentStage === 'fotos') return '/dance/' + currentDance + '/video/';
    }
    return null;
}