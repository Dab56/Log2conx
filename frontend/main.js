// Connection management
let ws = null;
const logBody = document.getElementById('log-body');
const formatToggle = document.getElementById('format-toggle');
const clearBtn = document.getElementById('clear-btn');

const connections = {
    conn1: {
        host: document.getElementById('host-conn1'),
        port: document.getElementById('port-conn1'),
        btn: document.getElementById('btn-conn1'),
        status: document.getElementById('status-conn1'),
        state: 'disconnected'
    },
    conn2: {
        host: document.getElementById('host-conn2'),
        port: document.getElementById('port-conn2'),
        btn: document.getElementById('btn-conn2'),
        status: document.getElementById('status-conn2'),
        state: 'disconnected'
    }
};

// WebSocket setup
function connectWS() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    // During local dev, we might need to point to 8000 explicitly
    const host = window.location.hostname || 'localhost';
    const wsUrl = `${protocol}//${host}:8000/ws`;

    ws = new WebSocket(wsUrl);

    ws.ononopen = () => {
        console.log('Connected to backend WebSocket');
    };

    ws.onmessage = (event) => {
        const message = JSON.parse(event.data);
        handleMessage(message);
    };

    ws.onclose = () => {
        console.log('Backend WebSocket closed. Reconnecting...');
        setTimeout(connectWS, 2000);
    };
}

function handleMessage(message) {
    if (message.type === 'status') {
        updateStatuses(message.data);
    } else if (message.type === 'data') {
        appendLogRow(message);
    }
}

function updateStatuses(statuses) {
    for (const [id, state] of Object.entries(statuses)) {
        const conn = connections[id];
        conn.state = state;
        conn.status.className = `status-indicator ${state}`;
        conn.btn.innerText = state === 'connected' ? 'Stop' : (state === 'connecting' ? 'Connecting...' : 'Start');
        conn.btn.disabled = state === 'connecting';
    }
}

function hexToAscii(hex) {
    let str = '';
    for (let i = 0; i < hex.length; i += 2) {
        const charCode = parseInt(hex.substr(i, 2), 16);
        // Display printable chars, otherwise use a dot or escape
        if (charCode >= 32 && charCode <= 126) {
            str += String.fromCharCode(charCode);
        } else {
            str += '.';
        }
    }
    return str;
}

function formatData(hex) {
    const mode = formatToggle.value;
    if (mode === 'ascii') {
        return hexToAscii(hex);
    }
    // Format hex for better readability (groups of 2)
    return hex.match(/.{1,2}/g).join(' ').toUpperCase();
}

function appendLogRow(msg) {
    const row = document.createElement('tr');
    row.className = `log-row-${msg.conn_id}`;

    // Convert timestamp to local readable format
    const time = new Date(msg.timestamp).toLocaleTimeString('en-US', {
        hour12: false,
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
        fractionalSecondDigits: 3
    });

    row.innerHTML = `
        <td class="col-time">${time}</td>
        <td class="col-source">${msg.conn_id === 'conn1' ? 'Connection 1' : 'Connection 2'}</td>
        <td class="col-data" data-raw="${msg.data}">${formatData(msg.data)}</td>
    `;

    logBody.appendChild(row);

    // Auto scroll to bottom
    const wrapper = document.querySelector('.table-wrapper');
    wrapper.scrollTop = wrapper.scrollHeight;

    // Limit rows to 1000 for performance
    if (logBody.children.length > 1000) {
        logBody.removeChild(logBody.firstChild);
    }
}

// UI Actions
function toggleConnection(connId) {
    const conn = connections[connId];
    if (conn.state === 'disconnected') {
        ws.send(JSON.stringify({
            type: 'start',
            conn_id: connId,
            host: conn.host.value,
            port: conn.port.value
        }));
    } else {
        ws.send(JSON.stringify({
            type: 'stop',
            conn_id: connId
        }));
    }
}

connections.conn1.btn.onclick = () => toggleConnection('conn1');
connections.conn2.btn.onclick = () => toggleConnection('conn2');

formatToggle.onchange = () => {
    // Update all existing rows
    const rows = logBody.querySelectorAll('td.col-data');
    rows.forEach(cell => {
        const raw = cell.getAttribute('data-raw');
        cell.innerText = formatData(raw);
    });
};

clearBtn.onclick = () => {
    logBody.innerHTML = '';
};

// Start
connectWS();
