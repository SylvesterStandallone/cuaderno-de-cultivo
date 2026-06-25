/*
 * calendario.js — Motor de calendario interactivo
 * Vistas: Mes | Semana (panorámica 52 semanas) | Año (12 meses)
 * Soporte Gantt: eventos de varios días con línea de color continua
 */

let allSchedules = [];
let scheduleMap = {}; // { 'YYYY-MM-DD': [ { ...schedule, _ganttState } ] }
let categoriesMap = {};
let currentDate = new Date();
let currentView = 'month';

// Referencias DOM — se asignan después de DOMContentLoaded
let viewMonthBtn, viewWeekBtn, viewYearBtn, btnPrev, btnNext, btnToday, calTitle, container;

document.addEventListener('DOMContentLoaded', () => {
    viewMonthBtn = document.getElementById('view-month');
    viewWeekBtn  = document.getElementById('view-week');
    viewYearBtn  = document.getElementById('view-year');
    btnPrev      = document.getElementById('btn-prev');
    btnNext      = document.getElementById('btn-next');
    btnToday     = document.getElementById('btn-today');
    calTitle     = document.getElementById('cal-title');
    container    = document.getElementById('calendar-container');

    loadSchedules();

    viewMonthBtn.addEventListener('click', () => setView('month'));
    viewWeekBtn.addEventListener('click',  () => setView('week'));
    viewYearBtn.addEventListener('click',  () => setView('year'));

    btnPrev.addEventListener('click',  () => navigate(-1));
    btnNext.addEventListener('click',  () => navigate(1));
    btnToday.addEventListener('click', () => { currentDate = new Date(); render(); });

    document.querySelectorAll('.modal-close').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.target.closest('.modal-overlay').classList.remove('active');
        });
    });
});

// ──────────────────────────────────────────────────────────────
// CARGA DE DATOS
// ──────────────────────────────────────────────────────────────
async function loadSchedules() {
    container.innerHTML = '<p class="no-tasks">Cargando tu cronograma...</p>';
    try {
        const [schedules, categories] = await Promise.all([
            API.get('/api/calendario/schedules/'),
            API.get('/api/calendario/schedulecategories/')
        ]);
        allSchedules = schedules;
        categoriesMap = Object.fromEntries(categories.map(c => [c.id, c]));
        buildScheduleMap();
        render();
    } catch (err) {
        console.error(err);
        container.innerHTML = '<p style="color:#f87171; padding:2rem;">Error cargando el calendario. Verifica que hayas iniciado sesión.</p>';
    }
}

/**
 * buildScheduleMap — Expande cada evento (con fecha_fin y recurrencia)
 * en entradas individuales por día. Marca el estado Gantt de cada día.
 */
function buildScheduleMap() {
    scheduleMap = {};

    allSchedules.forEach(s => {
        const startStr = s.fecha;
        if (!startStr) return;

        const startDate = parseLocalDate(startStr);
        const endDate   = s.fecha_fin ? parseLocalDate(s.fecha_fin) : new Date(startDate);

        // Duración base en días
        const durationDays = daysBetween(startDate, endDate);

        // Límite de expansión de recurrencia (máx 2 años para no saturar)
        let recurLimit = new Date(startDate);
        recurLimit.setFullYear(recurLimit.getFullYear() + 2);
        if (s.recurrencia_fin) {
            const rf = parseLocalDate(s.recurrencia_fin);
            if (rf < recurLimit) recurLimit = rf;
        }

        // Si no hay recurrencia, el límite es la propia fecha de inicio
        const hasRecurrence = s.recurrencia && s.recurrencia !== 'ninguna';
        if (!hasRecurrence) recurLimit = new Date(startDate);

        let occurrenceStart = new Date(startDate);

        while (occurrenceStart <= recurLimit) {
            const occurrenceEnd = new Date(occurrenceStart);
            occurrenceEnd.setDate(occurrenceEnd.getDate() + durationDays);

            // Marcar cada día de esta ocurrencia
            for (let d = 0; d <= durationDays; d++) {
                const day = new Date(occurrenceStart);
                day.setDate(day.getDate() + d);
                const dayStr = localDateString(day);

                let ganttState = 'single';
                if (durationDays > 0) {
                    if (d === 0)             ganttState = 'start';
                    else if (d === durationDays) ganttState = 'end';
                    else                     ganttState = 'middle';
                }

                if (!scheduleMap[dayStr]) scheduleMap[dayStr] = [];
                scheduleMap[dayStr].push({ ...s, _ganttState: ganttState, _occStart: localDateString(occurrenceStart) });
            }

            // Avanzar recurrencia
            if (!hasRecurrence) break;
            if (s.recurrencia === 'diaria') {
                occurrenceStart.setDate(occurrenceStart.getDate() + 1);
            } else if (s.recurrencia === 'semanal') {
                occurrenceStart.setDate(occurrenceStart.getDate() + 7);
            } else if (s.recurrencia === 'mensual') {
                occurrenceStart.setMonth(occurrenceStart.getMonth() + 1);
            } else {
                break;
            }
        }
    });
}

// ──────────────────────────────────────────────────────────────
// UTILIDADES DE FECHAS
// ──────────────────────────────────────────────────────────────
function parseLocalDate(str) {
    const [y, m, d] = str.split('-').map(Number);
    return new Date(y, m - 1, d, 12, 0, 0); // mediodía evita cambios de TZ
}

function localDateString(d) {
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    return `${y}-${m}-${day}`;
}

function daysBetween(a, b) {
    return Math.round(Math.abs(b - a) / 86400000);
}

// ──────────────────────────────────────────────────────────────
// CONTROL DE VISTAS
// ──────────────────────────────────────────────────────────────
const MONTHS = ['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'];
const DAY_NAMES = ['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'];

function setView(view) {
    currentView = view;
    viewMonthBtn.classList.toggle('active', view === 'month');
    viewWeekBtn.classList.toggle('active',  view === 'week');
    viewYearBtn.classList.toggle('active',  view === 'year');
    render();
}

function navigate(dir) {
    if      (currentView === 'month') currentDate.setMonth(currentDate.getMonth() + dir);
    else if (currentView === 'week')  currentDate.setDate(currentDate.getDate() + dir * 7);
    else if (currentView === 'year')  currentDate.setFullYear(currentDate.getFullYear() + dir);
    render();
}

function render() {
    if      (currentView === 'month') renderMonth();
    else if (currentView === 'week')  renderWeek();
    else if (currentView === 'year')  renderYear();
}

// ──────────────────────────────────────────────────────────────
// VISTA MENSUAL — cuadrícula 7×6
// ──────────────────────────────────────────────────────────────
function renderMonth() {
    const year  = currentDate.getFullYear();
    const month = currentDate.getMonth();
    calTitle.textContent = `${MONTHS[month]} ${year}`;

    // Primer día visible (lunes de la semana que contiene el 1er del mes)
    const firstOfMonth    = new Date(year, month, 1, 12);
    const firstDayOfWeek  = firstOfMonth.getDay() || 7; // 1=Lun … 7=Dom
    const gridStart       = new Date(year, month, 1 - (firstDayOfWeek - 1), 12);

    const todayStr = localDateString(new Date());

    let html = '<div class="cal-grid-month">';
    // Cabecera días
    DAY_NAMES.forEach(d => html += `<div class="cal-header-day">${d}</div>`);

    for (let i = 0; i < 42; i++) {
        const cur = new Date(gridStart);
        cur.setDate(gridStart.getDate() + i);
        const dateStr      = localDateString(cur);
        const otherMonth   = cur.getMonth() !== month;
        const isToday      = dateStr === todayStr;
        const events       = scheduleMap[dateStr] || [];

        html += `<div class="cal-day ${otherMonth ? 'other-month' : ''} ${isToday ? 'today' : ''}" onclick="openDayModal('${dateStr}')">
            <span class="cal-day-num">${cur.getDate()}</span>
            <div class="cal-events-container">${buildGanttBars(events, i % 7, (i % 7) === 6)}</div>
        </div>`;
    }

    html += '</div>';
    container.innerHTML = html;
}

// ──────────────────────────────────────────────────────────────
// VISTA SEMANAL PANORÁMICA — 1 fila por semana, 7 columnas (días)
// ──────────────────────────────────────────────────────────────
function renderWeek() {
    const year = currentDate.getFullYear();
    calTitle.textContent = `Semanas de ${year}`;

    // Primer lunes del año
    const jan1 = new Date(year, 0, 1, 12);
    const jan1Day = jan1.getDay() || 7;
    const firstMonday = new Date(year, 0, 1 - (jan1Day - 1), 12);

    const todayStr = localDateString(new Date());

    let html = `
        <div style="overflow-x:auto; -webkit-overflow-scrolling:touch;">
        <table class="cal-week-table">
            <thead>
                <tr>
                    <th class="cal-week-num-header">Sem</th>
                    ${DAY_NAMES.map(d => `<th class="cal-header-day">${d}</th>`).join('')}
                </tr>
            </thead>
            <tbody>
    `;

    for (let w = 0; w < 52; w++) {
        html += '<tr>';
        html += `<td class="cal-week-num">${w + 1}</td>`;

        for (let d = 0; d < 7; d++) {
            const cur = new Date(firstMonday);
            cur.setDate(firstMonday.getDate() + w * 7 + d);
            const dateStr  = localDateString(cur);
            const isToday  = dateStr === todayStr;
            const events   = scheduleMap[dateStr] || [];
            const isNotYear = cur.getFullYear() !== year;

            html += `<td class="cal-week-cell ${isToday ? 'today' : ''} ${isNotYear ? 'other-month' : ''}" onclick="openDayModal('${dateStr}')">
                <span class="cal-week-day-num">${cur.getDate()}<small>${MONTHS[cur.getMonth()].substring(0,3)}</small></span>
                <div class="cal-events-container">${buildGanttBars(events, d, d === 6)}</div>
            </td>`;
        }
        html += '</tr>';
    }

    html += '</tbody></table></div>';
    container.innerHTML = html;

    // Scroll automático a la semana actual
    const todayEl = container.querySelector('.today');
    if (todayEl) todayEl.scrollIntoView({ block: 'center', behavior: 'smooth' });
}

// ──────────────────────────────────────────────────────────────
// VISTA ANUAL — 12 mini-calendarios
// ──────────────────────────────────────────────────────────────
function renderYear() {
    const year = currentDate.getFullYear();
    calTitle.textContent = `${year}`;

    const todayStr = localDateString(new Date());
    let html = '<div class="cal-grid-year">';

    for (let m = 0; m < 12; m++) {
        html += `<div class="cal-mini-month">
            <h4>${MONTHS[m]}</h4>
            <div class="cal-mini-grid">`;

        // Cabecera letras días
        DAY_NAMES.forEach(d => html += `<div class="cal-mini-header">${d[0]}</div>`);

        const firstOfMonth   = new Date(year, m, 1, 12);
        const firstDayOfWeek = firstOfMonth.getDay() || 7;
        // Celdas vacías al inicio
        for (let i = 1; i < firstDayOfWeek; i++) html += '<div></div>';

        const daysInMonth = new Date(year, m + 1, 0).getDate();
        for (let d = 1; d <= daysInMonth; d++) {
            const dateStr  = `${year}-${String(m+1).padStart(2,'0')}-${String(d).padStart(2,'0')}`;
            const isToday  = dateStr === todayStr;
            const events   = scheduleMap[dateStr] || [];

            if (events.length > 0) {
                // Mostrar barra del color de la primera categoría
                const cat = categoriesMap[events[0].categoria] || { color: '#60a5fa' };
                const hasMultiple = events.length > 1;
                html += `<div class="cal-mini-day has-event ${isToday ? 'today' : ''}"
                    style="background:${cat.color}30; border:1px solid ${cat.color};"
                    onclick="openDayModal('${dateStr}')"
                    title="${events.map(e=>e.titulo).join(', ')}">
                    <span style="color:${cat.color}; font-weight:700;">${d}</span>
                    ${hasMultiple ? `<span class="cal-mini-dot-more">+${events.length}</span>` : ''}
                </div>`;
            } else {
                html += `<div class="cal-mini-day ${isToday ? 'today' : ''}" onclick="openDayModal('${dateStr}')">${d}</div>`;
            }
        }
        html += '</div></div>';
    }
    html += '</div>';
    container.innerHTML = html;
}

// ──────────────────────────────────────────────────────────────
// GANTT: construir barras por celda
// La llave del estilo Gantt es manejar el borde de semana:
//   - Si es el último día de fila (colIndex===6), forzar 'end'
//   - Si es el primero (colIndex===0), forzar 'start' si venía de 'middle'
// ──────────────────────────────────────────────────────────────
function buildGanttBars(events, colIndex, isLastCol) {
    if (!events || events.length === 0) return '';

    return events.map(ev => {
        const cat = categoriesMap[ev.categoria] || { color: '#60a5fa', nombre: '' };
        let state = ev._ganttState || 'single';

        // Corregir bordes en quiebres de fila
        if (isLastCol && (state === 'start' || state === 'middle')) state = 'end-row';
        if (colIndex === 0 && (state === 'middle' || state === 'end')) state = 'start-row';

        const showText = (state === 'single' || state === 'start' || state === 'start-row');
        const label = showText ? `<span class="cal-bar-text">${ev.titulo}</span>` : '';

        // Dot para mobile
        const dot = `<span class="cal-event-dot" style="background:${cat.color}"></span>`;

        return `<div class="cal-gantt-bar gantt-${state}" style="--ev-color:${cat.color};" onclick="event.stopPropagation(); openDayModal('${ev._occStart || localDateString(new Date())}')">
            ${label}${dot}
        </div>`;
    }).join('');
}

// ──────────────────────────────────────────────────────────────
// MODAL DE EVENTOS DEL DÍA
// ──────────────────────────────────────────────────────────────
function openDayModal(dateStr) {
    const events = scheduleMap[dateStr] || [];

    // Formatear la fecha para mostrarla en el título
    const [y, m, d] = dateStr.split('-');
    const readable = `${d} de ${MONTHS[parseInt(m)-1]} de ${y}`;
    document.getElementById('modal-day-title').textContent = `📅 ${readable}`;

    const evContainer = document.getElementById('modal-day-events');

    if (events.length === 0) {
        evContainer.innerHTML = '<p class="no-tasks" style="color:var(--color-muted);">Sin eventos para este día.</p>';
    } else {
        // Deduplicar: si un evento aparece varias veces (start, middle, end), mostrar solo una tarjeta
        const seen = new Set();
        const uniqueEvents = events.filter(ev => {
            const key = `${ev.id}-${ev._occStart}`;
            if (seen.has(key)) return false;
            seen.add(key);
            return true;
        });

        evContainer.innerHTML = uniqueEvents.map(ev => {
            const cat = categoriesMap[ev.categoria] || { color: '#60a5fa', nombre: 'Sin categoría' };
            const badgeMap = { planificado: 'badge-planeada', completado: 'badge-activa', cancelado: 'badge-descartada' };
            const badgeClass = badgeMap[ev.estado] || 'badge-planeada';
            const duracion = ev.fecha_fin ? ` → ${ev.fecha_fin}` : '';
            const recurrencia = ev.recurrencia && ev.recurrencia !== 'ninguna' ? `<span style="font-size:0.75rem; color:var(--color-muted); margin-left:0.5rem;">🔁 ${ev.recurrencia}</span>` : '';

            return `<div style="background:rgba(255,255,255,0.03); padding:1rem; border-radius:10px; border-left:4px solid ${cat.color};">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.5rem;">
                    <span style="font-size:0.78rem; color:${cat.color}; font-weight:700; text-transform:uppercase;">${cat.nombre}</span>
                    <span class="badge ${badgeClass}">${ev.estado}</span>
                </div>
                <div style="font-weight:700; font-size:1.05rem; line-height:1.3;">${ev.titulo}</div>
                <div style="font-size:0.8rem; color:var(--color-muted); margin-top:0.3rem;">${ev.fecha}${duracion}${recurrencia}</div>
                ${ev.notas ? `<div style="font-size:0.85rem; color:var(--color-muted); margin-top:0.5rem; padding-top:0.5rem; border-top:1px solid var(--color-border);">${ev.notas}</div>` : ''}
            </div>`;
        }).join('');
    }

    document.getElementById('modal-day').classList.add('active');
}
