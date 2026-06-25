/**
 * main.js — helpers de cliente para Calendario de Cultivo
 *
 * Lee el token JWT del parámetro ?token= de la URL y lo adjunta
 * automáticamente en las cabeceras Authorization de los fetch() a /api/.
 */

(function () {
  "use strict";

  // ── Leer token de la URL ─────────────────────────────────────────────────
  const params = new URLSearchParams(window.location.search);
  const token = params.get("token") || localStorage.getItem("cultivo_jwt");

  if (token) {
    // Persistir en localStorage para no necesitar el ?token= en cada recarga
    localStorage.setItem("cultivo_jwt", token);
  }

  /**
   * Wrapper de fetch que adjunta automáticamente el JWT.
   * Uso: apiFetch('/api/cultivo/plants/')
   */
  window.apiFetch = function (url, options = {}) {
    const jwt = localStorage.getItem("cultivo_jwt");
    const headers = {
      "Content-Type": "application/json",
      ...(jwt ? { Authorization: `Bearer ${jwt}` } : {}),
      ...(options.headers || {}),
    };
    return fetch(url, { ...options, headers });
  };

  // ── Verificar autenticación al cargar ────────────────────────────────────
  if (!token && !localStorage.getItem("cultivo_jwt")) {
    console.warn("[cultivo] No hay token JWT. Las llamadas a la API requieren autenticación.");
  }
})();
