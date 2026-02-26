const socket = io();

// UI Elements
const startBtn = document.getElementById('start-btn');
const stopBtn = document.getElementById('stop-btn');
const buyBtn = document.getElementById('buy-btn');
const sellBtn = document.getElementById('sell-btn');
const backtestBtn = document.getElementById('backtest-btn');
const botStatus = document.getElementById('bot-running-status');
const balanceEl = document.getElementById('current-balance');
const positionsEl = document.getElementById('open-positions');
const priceEl = document.getElementById('current-price');
const drawdownEl = document.getElementById('max-drawdown');
const sharpeEl = document.getElementById('sharpe-ratio');
const logsTable = document.querySelector('#logs-table tbody');
const connectionStatus = document.getElementById('connection-status');
const taskProgress = document.getElementById('task-progress');
const taskName = document.getElementById('task-name');
const taskPercentage = document.getElementById('task-percentage');

let priceData = {
    x: [],
    y: [],
    type: 'scatter',
    mode: 'lines',
    line: { color: '#03dac6' }
};

const layout = {
    paper_bgcolor: 'rgba(0,0,0,0)',
    plot_bgcolor: 'rgba(0,0,0,0)',
    font: { color: '#e0e0e0' },
    margin: { t: 10, b: 40, l: 60, r: 10 },
    xaxis: { gridcolor: '#333' },
    yaxis: { gridcolor: '#333' }
};

Plotly.newPlot('price-chart', [priceData], layout);

socket.on('connect', () => {
    connectionStatus.innerText = 'Connected';
    connectionStatus.style.color = '#4caf50';
});

socket.on('disconnect', () => {
    connectionStatus.innerText = 'Disconnected';
    connectionStatus.style.color = '#cf6679';
});

socket.on('status_update', (data) => {
    priceEl.innerText = `$${data.price.toFixed(2)}`;
    balanceEl.innerText = `$${data.balance.toFixed(2)}`;
    positionsEl.innerText = data.positions;

    if (data.running) {
        botStatus.innerText = 'Running';
        botStatus.className = 'active';
        startBtn.disabled = true;
        stopBtn.disabled = false;
    } else {
        botStatus.innerText = 'Stopped';
        botStatus.className = 'inactive';
        startBtn.disabled = false;
        stopBtn.disabled = true;
    }

    // Update chart
    const time = new Date().toLocaleTimeString();
    Plotly.extendTraces('price-chart', { x: [[time]], y: [[data.price]] }, [0]);
});

socket.on('bot_update', (data) => {
    console.log(data.message);
    fetchStatus(); // Refresh status and logs
});

socket.on('progress_update', (data) => {
    taskProgress.style.display = 'block';
    taskName.innerText = data.task;
    taskPercentage.innerText = data.percentage;
    if (data.percentage >= 100) {
        setTimeout(() => { taskProgress.style.display = 'none'; }, 2000);
    }
});

function fetchStatus() {
    fetch('/api/status')
        .then(res => res.json())
        .then(data => {
            updateUI(data);
        });
}

function updateUI(data) {
    balanceEl.innerText = `$${data.balance.toFixed(2)}`;
    positionsEl.innerText = data.positions.length;

    // Update logs
    logsTable.innerHTML = '';
    data.history.forEach(trade => {
        const row = logsTable.insertRow(0);
        row.insertCell(0).innerText = new Date(trade.time * 1000).toLocaleString();
        row.insertCell(1).innerText = trade.side;
        row.insertCell(2).innerText = trade.price;
        row.insertCell(3).innerText = trade.quantity;
    });
}

startBtn.addEventListener('click', () => {
    fetch('/api/start', { method: 'POST' });
});

stopBtn.addEventListener('click', () => {
    fetch('/api/stop', { method: 'POST' });
});

buyBtn.addEventListener('click', () => {
    fetch('/api/manual_buy', { method: 'POST' });
});

sellBtn.addEventListener('click', () => {
    fetch('/api/manual_sell', { method: 'POST' });
});

backtestBtn.addEventListener('click', () => {
    fetch('/api/backtest', { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            alert(`Backtest Results:\nReturn: ${data.total_return_pct.toFixed(2)}%\nSharpe: ${data.sharpe_ratio.toFixed(2)}\nMax Drawdown: ${data.max_drawdown.toFixed(2)}%`);
            drawdownEl.innerText = `${data.max_drawdown.toFixed(2)}%`;
            sharpeEl.innerText = data.sharpe_ratio.toFixed(2);
        });
});

// Initial fetch
fetchStatus();
setInterval(fetchStatus, 5000);
