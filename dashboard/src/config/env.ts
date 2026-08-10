/**
 * Typed environment configuration.
 *
 * Vite exposes only `VITE_`-prefixed variables to the client. Reading them
 * through this module rather than `import.meta.env` directly keeps the defaults
 * in one place and gives the rest of the app a typed surface.
 */

interface Env {
  apiBaseUrl: string;
  wsBaseUrl: string;
  mapTileProvider: string;
  mapLinkTemplate: string;
}

export const env: Env = {
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1",
  wsBaseUrl: import.meta.env.VITE_WS_BASE_URL ?? "ws://localhost:8000/api/v1",
  mapTileProvider:
    import.meta.env.VITE_MAP_TILE_PROVIDER ??
    "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
  mapLinkTemplate:
    import.meta.env.VITE_MAP_LINK_TEMPLATE ??
    "https://www.google.com/maps/search/?api=1&query={lat},{lng}",
};

/** Health endpoint sits outside /api/v1 — it is infrastructure, not API surface. */
export const healthUrl = env.apiBaseUrl.replace(/\/api\/v1\/?$/, "") + "/health";
