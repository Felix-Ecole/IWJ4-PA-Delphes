FROM node:22-alpine AS builder

WORKDIR /app

ARG VITE_API_BASE_URL=/api
ARG VITE_GLITCHTIP_DSN=
ARG VITE_GLITCHTIP_TRACES_SAMPLE_RATE=0
ARG VITE_UMAMI_SCRIPT_URL=
ARG VITE_UMAMI_WEBSITE_ID=

ENV VITE_API_BASE_URL=$VITE_API_BASE_URL \
    VITE_GLITCHTIP_DSN=$VITE_GLITCHTIP_DSN \
    VITE_GLITCHTIP_TRACES_SAMPLE_RATE=$VITE_GLITCHTIP_TRACES_SAMPLE_RATE \
    VITE_UMAMI_SCRIPT_URL=$VITE_UMAMI_SCRIPT_URL \
    VITE_UMAMI_WEBSITE_ID=$VITE_UMAMI_WEBSITE_ID

COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund || npm install --no-audit --no-fund

COPY . .
RUN npm run build


FROM nginx:alpine AS runtime

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY docker-entrypoint.sh /docker-entrypoint.sh
RUN chmod +x /docker-entrypoint.sh
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80
ENTRYPOINT ["/docker-entrypoint.sh"]
