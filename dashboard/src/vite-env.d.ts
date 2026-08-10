/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL?: string;
  readonly VITE_WS_BASE_URL?: string;
  readonly VITE_MAP_TILE_PROVIDER?: string;
  readonly VITE_MAP_LINK_TEMPLATE?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
