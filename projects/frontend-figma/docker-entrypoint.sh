#!/bin/sh
set -eu

cat <<EOF > /srv/env-config.js
window.__DELPHES_CONFIG__ = {
  VITE_GLITCHTIP_DSN: "${VITE_GLITCHTIP_DSN:-}",
  VITE_GLITCHTIP_TRACES_SAMPLE_RATE: "${VITE_GLITCHTIP_TRACES_SAMPLE_RATE:-0}",
  VITE_UMAMI_SCRIPT_URL: "${VITE_UMAMI_SCRIPT_URL:-}",
  VITE_UMAMI_WEBSITE_ID: "${VITE_UMAMI_WEBSITE_ID:-}"
};
EOF

exec caddy run --config /etc/caddy/Caddyfile --adapter caddyfile
