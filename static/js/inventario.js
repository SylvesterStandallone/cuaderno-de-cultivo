/**
 * inventario.js — Lógica del Inventario / Stash
 * Consulta el endpoint /api/cultivo/genetics/stash/ y renderiza
 * tarjetas tipo marketplace agrupadas por genética.
 */
document.addEventListener('DOMContentLoaded', () => {
    loadStash();
});

async function loadStash() {
    const container = document.getElementById('stash-container');
    const totalBadge = document.getElementById('stash-total');

    try {
        const stashData = await API.get('/api/cultivo/genetics/stash/');

        if (!stashData || stashData.length === 0) {
            renderEmptyState(container, totalBadge);
            return;
        }

        // Calcular total general
        const totalGramos = stashData.reduce((sum, item) => sum + parseFloat(item.total_gramos), 0);
        totalBadge.textContent = `${totalGramos.toFixed(1)} g totales`;

        // Renderizar tarjetas
        container.innerHTML = stashData.map(item => renderStrainCard(item)).join('');

    } catch (err) {
        console.error('Error al cargar inventario:', err);
        container.innerHTML = `
            <div class="stash-empty">
                <div class="stash-empty-icon">⚠️</div>
                <h3>Error al cargar</h3>
                <p>No se pudo conectar con la API. ¿Iniciaste sesión?</p>
            </div>
        `;
        totalBadge.textContent = '—';
    }
}

function renderStrainCard(item) {
    const gramos = parseFloat(item.total_gramos);
    // Elegir icono según cantidad
    let icon = '🌿';
    if (gramos >= 100) icon = '🏆';
    else if (gramos >= 50) icon = '🔥';
    else if (gramos >= 20) icon = '✨';

    return `
        <div class="strain-card">
            <span class="strain-card-icon">${icon}</span>
            <div class="strain-card-name">${item.nombre}</div>
            <div class="strain-card-grams">${gramos.toFixed(1)}</div>
            <div class="strain-card-unit">gramos</div>
            <span class="strain-card-tooltip" data-tooltip="Peso seco manicurado y enfrascado">
                ⓘ En seco
            </span>
        </div>
    `;
}

function renderEmptyState(container, totalBadge) {
    totalBadge.textContent = '0 g';
    container.innerHTML = `
        <div class="stash-empty" style="grid-column: 1 / -1;">
            <div class="stash-empty-icon">🎒</div>
            <h3>Tu inventario está vacío</h3>
            <p>Cuando coseches tus plantas y registres los gramos en seco,
               aparecerán aquí como tarjetas agrupadas por genética.</p>
        </div>
    `;
}
