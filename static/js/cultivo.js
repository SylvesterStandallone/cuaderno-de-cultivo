document.addEventListener('DOMContentLoaded', () => {
    loadData();

    // Eventos de modales principales
    document.getElementById('btn-new-plant').addEventListener('click', () => openModal('modal-plant'));
    document.querySelectorAll('.modal-close').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.target.closest('.modal-overlay').classList.remove('active');
        });
    });

    // Toggle: separar fecha de inicio y fecha de registro
    document.getElementById('toggle-fecha-registro').addEventListener('change', (e) => {
        const group = document.getElementById('group-fecha-registro');
        group.style.display = e.target.checked ? 'block' : 'none';
        // Si se oculta, limpiar el campo
        if (!e.target.checked) {
            document.getElementById('plant-fecha-registro').value = '';
        }
    });

    // Submits
    document.getElementById('form-plant').addEventListener('submit', handlePlantSubmit);
    document.getElementById('form-genetic').addEventListener('submit', handleGeneticSubmit);
    document.getElementById('form-lot').addEventListener('submit', handleLotSubmit);
});

// Variables globales para guardar estado
let currentGenetics = [];
let currentLots = [];

async function loadData() {
    const container = document.getElementById('plants-container');
    container.innerHTML = '<p class="no-tasks">Cargando tus plantas...</p>';

    try {
        const [plants, genetics, lots] = await Promise.all([
            API.get('/api/cultivo/plants/'),
            API.get('/api/cultivo/genetics/'),
            API.get('/api/cultivo/lots/')
        ]);
        
        currentGenetics = genetics;
        currentLots = lots;
        
        renderPlants(plants);
        updateSelects();
    } catch (err) {
        console.error(err);
        container.innerHTML = '<p class="error" style="color:#f87171">Error cargando datos de la API. ¿Iniciaste sesión?</p>';
    }
}

function renderPlants(plants) {
    const container = document.getElementById('plants-container');
    if (!plants || plants.length === 0) {
        container.innerHTML = '<p class="no-tasks">No tienes plantas registradas aún. ¡Añade tu primera planta!</p>';
        return;
    }

    const genMap = Object.fromEntries(currentGenetics.map(g => [g.id, g.nombre]));
    const lotMap = Object.fromEntries(currentLots.map(l => [l.id, l.nombre]));

    container.innerHTML = plants.map(p => `
        <div class="data-card">
            <div class="data-card-header">
                <h3 class="data-card-title">🪴 ${p.nombre}</h3>
                <span class="badge badge-${p.estado}">${p.estado}</span>
            </div>
            <p style="margin-bottom:0.4rem; color:var(--color-muted); font-size:0.9rem;">
                <strong style="color:var(--color-text)">Genética:</strong> ${genMap[p.genetic] || 'Desconocida'}
            </p>
            <p style="margin-bottom:0.4rem; color:var(--color-muted); font-size:0.9rem;">
                <strong style="color:var(--color-text)">Lote:</strong> ${p.lot ? lotMap[p.lot] : 'Sin lote'}
            </p>
            <p style="margin-bottom:0.4rem; color:var(--color-muted); font-size:0.9rem;">
                <strong style="color:var(--color-text)">Fecha de inicio:</strong> ${p.fecha_inicio || 'N/A'}
            </p>
            ${p.notas ? `<div style="margin-top:1rem; padding-top:1rem; border-top:1px solid var(--color-border); font-size:0.85rem; color:var(--color-muted)">${p.notas}</div>` : ''}
        </div>
    `).join('');
}

function updateSelects() {
    const genSelect = document.getElementById('plant-genetic');
    if (currentGenetics.length === 0) {
        genSelect.innerHTML = '<option value="">(Crea una Genética primero usando el botón +)</option>';
    } else {
        genSelect.innerHTML = currentGenetics.map(g => `<option value="${g.id}">${g.nombre}</option>`).join('');
    }
    
    const lotSelect = document.getElementById('plant-lot');
    if (currentLots.length === 0) {
        lotSelect.innerHTML = '<option value="">(Crea un Lote primero usando el botón +)</option>';
    } else {
        lotSelect.innerHTML = currentLots.map(l => `<option value="${l.id}">${l.nombre}</option>`).join('');
    }
}

function openModal(id) {
    document.getElementById(id).classList.add('active');
    
    if (id === 'modal-plant') {
        const fechaInput = document.getElementById('plant-fecha-inicio');
        if (!fechaInput.value) {
            fechaInput.value = new Date().toISOString().split('T')[0];
        }
    }
}

// ── Manejo de Formularios ──────────────────────────────────────────────────

async function handleGeneticSubmit(e) {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    btn.disabled = true;
    btn.textContent = 'Guardando...';

    const data = {
        nombre: document.getElementById('genetic-nombre').value,
        descripcion: document.getElementById('genetic-desc').value
    };

    try {
        const newGen = await API.post('/api/cultivo/genetics/', data);
        currentGenetics.push(newGen);
        updateSelects();
        
        // Auto-seleccionar
        document.getElementById('plant-genetic').value = newGen.id;
        
        document.getElementById('modal-genetic').classList.remove('active');
        e.target.reset();
    } catch (err) {
        alert("Error al guardar Genética. Verifica que el nombre no exista ya.");
        console.error(err);
    } finally {
        btn.disabled = false;
        btn.textContent = 'Crear Genética';
    }
}

async function handleLotSubmit(e) {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    btn.disabled = true;
    btn.textContent = 'Guardando...';

    const data = {
        nombre: document.getElementById('lot-nombre').value,
        descripcion: document.getElementById('lot-desc').value
    };

    try {
        const newLot = await API.post('/api/cultivo/lots/', data);
        currentLots.push(newLot);
        updateSelects();
        
        // Auto-seleccionar
        document.getElementById('plant-lot').value = newLot.id;
        
        document.getElementById('modal-lot').classList.remove('active');
        e.target.reset();
    } catch (err) {
        alert("Error al guardar Lote.");
        console.error(err);
    } finally {
        btn.disabled = false;
        btn.textContent = 'Crear Lote';
    }
}

async function handlePlantSubmit(e) {
    e.preventDefault();
    const btnSubmit = e.target.querySelector('button[type="submit"]');
    btnSubmit.disabled = true;
    btnSubmit.textContent = 'Guardando...';

    const baseName  = document.getElementById('plant-nombre').value;
    const cantidad  = parseInt(document.getElementById('plant-cantidad').value, 10);
    const genetic   = document.getElementById('plant-genetic').value;
    const lot       = document.getElementById('plant-lot').value;
    const estado    = document.getElementById('plant-estado').value;
    const fechaInicio = document.getElementById('plant-fecha-inicio').value;
    const notas     = document.getElementById('plant-notas').value;

    // Fecha de registro: si el toggle está activo y tiene valor, usar ese; si no, igual a inicio
    const toggleActivo  = document.getElementById('toggle-fecha-registro').checked;
    const fechaRegistroVal = document.getElementById('plant-fecha-registro').value;
    const fechaRegistro  = toggleActivo && fechaRegistroVal ? fechaRegistroVal : fechaInicio;

    if (!lot || !genetic) {
        alert("Genética y Lote son obligatorios. Crea uno usando los botones '+'.");
        btnSubmit.disabled = false;
        btnSubmit.textContent = 'Guardar Planta(s)';
        return;
    }
    if (!fechaInicio) {
        alert("La fecha de inicio es obligatoria.");
        btnSubmit.disabled = false;
        btnSubmit.textContent = 'Guardar Planta(s)';
        return;
    }

    // Gramos cosechados (solo si estado == cosechada)
    const cosechaGramosInput = document.getElementById('plant-cosecha-gramos');
    const cosechaGramos = cosechaGramosInput ? cosechaGramosInput.value : '';
    if (estado === 'cosechada' && !cosechaGramos) {
        alert("Debes indicar los gramos cosechados para finalizar la planta.");
        btnSubmit.disabled = false;
        btnSubmit.textContent = 'Guardar Planta(s)';
        return;
    }

    try {
        // Crear las plantas en lote (batch)
        for (let i = 1; i <= cantidad; i++) {
            const finalName = cantidad > 1 ? `${baseName} ${i}` : baseName;
            
            const pData = {
                nombre: finalName,
                genetic: genetic,
                lot: lot,
                estado: estado,
                fecha_inicio: fechaInicio,
                fecha_registro: fechaRegistro,
                notas: notas
            };

            // Incluir gramos solo si hay valor
            if (cosechaGramos) {
                pData.cosecha_gramos = parseFloat(cosechaGramos);
            }

            
            const newPlant = await API.post('/api/cultivo/plants/', pData);
            
            // Asignar calendario automático
            await assignDefaultSchedule(newPlant.id, newPlant.nombre);
        }
        
        document.getElementById('modal-plant').classList.remove('active');
        e.target.reset();
        await loadData();
    } catch (err) {
        alert("Error al guardar las plantas.");
        console.error(err);
    } finally {
        btnSubmit.disabled = false;
        btnSubmit.textContent = 'Guardar Planta(s)';
    }
}

// ── Lógica de Calendario Automático ──────────────────────────────────────────

let cachedCategory = null;

async function assignDefaultSchedule(plantId, plantName) {
    try {
        // Buscar o crear la categoría "Seguimiento"
        if (!cachedCategory) {
            const categories = await API.get('/api/calendario/schedulecategories/');
            let cat = categories.find(c => c.nombre.toLowerCase() === 'seguimiento');
            if (!cat) {
                cat = await API.post('/api/calendario/schedulecategories/', {
                    nombre: 'Seguimiento',
                    color: '#60a5fa' // Color azul claro
                });
            }
            cachedCategory = cat;
        }

        // Crear evento para dentro de 7 días
        const dateObj = new Date();
        dateObj.setDate(dateObj.getDate() + 7);
        const nextWeek = dateObj.toISOString().split('T')[0];

        const scheduleData = {
            titulo: `Revisión de rutina (${plantName})`,
            categoria: cachedCategory.id,
            plant: plantId,
            fecha: nextWeek,
            estado: 'planificado',
            notas: 'Evento automático creado al registrar la planta.'
        };

        await API.post('/api/calendario/schedules/', scheduleData);

    } catch (err) {
        console.error("Error al asignar calendario por defecto:", err);
    }
}
