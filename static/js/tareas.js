/*
 * tareas.js — Vista y creación de Rutinas
 */

let tareasCategories = [];
let tareasPlantas    = [];

document.addEventListener('DOMContentLoaded', () => {
    loadTareas();

    // Abrir modal
    document.getElementById('btn-new-tarea').addEventListener('click', () => {
        openTareaModal();
    });

    // Cerrar modales
    document.querySelectorAll('.modal-close').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.target.closest('.modal-overlay').classList.remove('active');
        });
    });

    // Submit nueva tarea
    document.getElementById('form-tarea').addEventListener('submit', handleTareaSubmit);
});

// ──────────────────────────────────────────────────────────────
// CARGA Y RENDER DE TAREAS
// ──────────────────────────────────────────────────────────────
async function loadTareas() {
    const container = document.getElementById('tareas-container');
    container.innerHTML = '<p class="no-tasks">Cargando tus rutinas...</p>';

    try {
        const [tasks, categories, plants] = await Promise.all([
            API.get('/api/tareas/tasks/'),
            API.get('/api/tareas/taskcategories/'),
            API.get('/api/cultivo/plants/')
        ]);

        tareasCategories = categories;
        tareasPlantas    = plants;

        const catMap   = Object.fromEntries(categories.map(c => [c.id, c]));
        const plantMap = Object.fromEntries(plants.map(p => [p.id, p]));

        if (!tasks || tasks.length === 0) {
            container.innerHTML = `
                <div style="grid-column: 1/-1; text-align: center; padding: 3rem; color: var(--color-muted);">
                    <div style="font-size: 3rem; margin-bottom: 1rem;">📋</div>
                    <p>No tenés rutinas registradas aún.</p>
                    <p style="font-size: 0.85rem; margin-top: 0.5rem;">Usá el botón <strong>+ Nueva Rutina</strong> para empezar.</p>
                </div>`;
            return;
        }

        // Ordenar: primero programadas/pospuestas, luego ejecutadas, luego canceladas
        const estadoOrder = { programado: 0, pospuesto: 1, ejecutado: 2, cancelado: 3 };
        tasks.sort((a, b) => {
            const oA = estadoOrder[a.estado] ?? 9;
            const oB = estadoOrder[b.estado] ?? 9;
            if (oA !== oB) return oA - oB;
            return (b.fecha || '').localeCompare(a.fecha || '');
        });

        const badgeMap = {
            ejecutado:  'badge-activa',
            programado: 'badge-planeada',
            cancelado:  'badge-descartada',
            pospuesto:  'badge-cosechada',
        };

        container.innerHTML = tasks.map(t => {
            const cat      = catMap[t.categoria]  || { nombre: 'General', color: '#94a3b8' };
            const planta   = plantMap[t.plant]    || { nombre: 'Desconocida' };
            const badgeCls = badgeMap[t.estado]   || 'badge-planeada';

            return `
            <div class="data-card" style="border-left: 4px solid ${cat.color}">
                <div class="data-card-header">
                    <h3 class="data-card-title">${t.titulo || '(Sin título)'}</h3>
                    <span class="badge ${badgeCls}">${t.estado}</span>
                </div>
                <p style="margin-bottom:0.3rem; color:var(--color-muted); font-size:0.9rem;">
                    <strong style="color:var(--color-text)">Categoría:</strong>
                    <span style="color:${cat.color}"> ${cat.nombre}</span>
                </p>
                <p style="margin-bottom:0.3rem; color:var(--color-muted); font-size:0.9rem;">
                    <strong style="color:var(--color-text)">Planta:</strong> 🪴 ${planta.nombre}
                </p>
                <p style="margin-bottom:0.3rem; color:var(--color-muted); font-size:0.9rem;">
                    <strong style="color:var(--color-text)">Fecha:</strong> ${t.fecha}
                </p>
                ${t.notas ? `<div style="margin-top:0.75rem; padding-top:0.75rem; border-top:1px solid var(--color-border); font-size:0.85rem; color:var(--color-muted)">${t.notas}</div>` : ''}
            </div>
            `;
        }).join('');

    } catch (err) {
        console.error(err);
        document.getElementById('tareas-container').innerHTML =
            '<p style="color:#f87171; padding:1rem;">Error cargando rutinas. Verificá que estés autenticado.</p>';
    }
}

// ──────────────────────────────────────────────────────────────
// MODAL: ABRIR Y POBLAR SELECTS
// ──────────────────────────────────────────────────────────────
function openTareaModal() {
    // Poblar categorías
    const catSelect = document.getElementById('tarea-categoria');
    if (tareasCategories.length === 0) {
        catSelect.innerHTML = '<option value="">Cargando...</option>';
    } else {
        catSelect.innerHTML = tareasCategories.map(c =>
            `<option value="${c.id}">${c.nombre}</option>`
        ).join('');
    }

    // Poblar plantas
    const plantSelect = document.getElementById('tarea-plant');
    if (tareasPlantas.length === 0) {
        plantSelect.innerHTML = '<option value="">No hay plantas — creá una primero</option>';
    } else {
        plantSelect.innerHTML = tareasPlantas.map(p =>
            `<option value="${p.id}">🪴 ${p.nombre}</option>`
        ).join('');
    }

    // Pre-llenar fecha con hoy
    document.getElementById('tarea-fecha').value = new Date().toISOString().split('T')[0];

    document.getElementById('modal-tarea').classList.add('active');
}

// ──────────────────────────────────────────────────────────────
// SUBMIT NUEVA TAREA
// ──────────────────────────────────────────────────────────────
async function handleTareaSubmit(e) {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    btn.disabled = true;
    btn.textContent = 'Guardando...';

    const data = {
        titulo:    document.getElementById('tarea-titulo').value,
        categoria: document.getElementById('tarea-categoria').value,
        plant:     document.getElementById('tarea-plant').value,
        estado:    document.getElementById('tarea-estado').value,
        fecha:     document.getElementById('tarea-fecha').value,
        notas:     document.getElementById('tarea-notas').value,
    };

    try {
        await API.post('/api/tareas/tasks/', data);
        document.getElementById('modal-tarea').classList.remove('active');
        e.target.reset();
        await loadTareas(); // Recargar la lista
    } catch (err) {
        console.error(err);
        alert('Error al guardar la rutina. Verificá los datos e intentá de nuevo.');
    } finally {
        btn.disabled = false;
        btn.textContent = 'Guardar Rutina';
    }
}
