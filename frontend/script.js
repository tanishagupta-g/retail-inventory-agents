const STAT_KEYS = ['day', 'store_stock', 'warehouse_stock', 'lost_sales', 'supplier_total_shipped'];

function showError(message) {
    const el = document.getElementById('error');
    el.textContent = message;
    el.hidden = !message;
}

function setButtonsDisabled(disabled) {
    document.querySelectorAll('button').forEach(btn => { btn.disabled = disabled; });
}

async function request(path, method = 'GET') {
    const res = await fetch(path, { method });
    if (!res.ok) {
        throw new Error(`${method} ${path} failed with status ${res.status}`);
    }
    return res.json();
}

function renderStats(state) {
    STAT_KEYS.forEach(key => {
        document.getElementById(key).textContent = state[key];
    });
}

function renderEvents(events) {
    const list = document.getElementById('events');
    list.replaceChildren(...events.map(text => {
        const li = document.createElement('li');
        li.textContent = text;
        return li;
    }));
}

function addHistoryRow(day) {
    const row = document.createElement('tr');
    [day.day, day.customer_demand, day.units_sold, day.forecasted_demand,
        day.restocked, day.store_stock, day.warehouse_stock].forEach(value => {
        const cell = document.createElement('td');
        cell.textContent = value;
        row.appendChild(cell);
    });
    if (day.units_sold < day.customer_demand) {
        row.classList.add('stockout');
    }
    document.getElementById('history').prepend(row);
}

async function runDays(count) {
    setButtonsDisabled(true);
    showError('');
    try {
        for (let i = 0; i < count; i++) {
            const day = await request('/simulate', 'POST');
            renderStats(day);
            renderEvents(day.events);
            addHistoryRow(day);
        }
    } catch (err) {
        showError(err.message);
    } finally {
        setButtonsDisabled(false);
    }
}

async function reset() {
    setButtonsDisabled(true);
    showError('');
    try {
        const state = await request('/reset', 'POST');
        renderStats(state);
        document.getElementById('history').replaceChildren();
        document.getElementById('events').innerHTML =
            '<li class="muted">Run the simulation to see what the agents do.</li>';
    } catch (err) {
        showError(err.message);
    } finally {
        setButtonsDisabled(false);
    }
}

document.getElementById('step-btn').addEventListener('click', () => runDays(1));
document.getElementById('step10-btn').addEventListener('click', () => runDays(10));
document.getElementById('reset-btn').addEventListener('click', reset);

request('/state').then(renderStats).catch(err => showError(err.message));
