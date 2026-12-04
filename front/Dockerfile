# Frontend Next.js: compilación autónoma (standalone) y ejecución sin root,
# solo con node. La imagen no lleva configuración: la URL de la API y Firebase se
# leen del entorno al ejecutar (API_URL, FIREBASE_*), así sirve para cualquier despliegue.
FROM node:22.23.5-alpine3.24 AS builder

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

ENV NEXT_TELEMETRY_DISABLED=1

RUN npm run build

FROM node:22.23.5-alpine3.24

# Actualizaciones de seguridad posteriores a la imagen base, y solo node: el
# servidor no necesita npm, yarn ni corepack.
RUN apk upgrade --no-cache \
 && rm -rf /usr/local/lib/node_modules /usr/local/bin/npm /usr/local/bin/npx \
    /usr/local/bin/corepack /usr/local/bin/yarn /usr/local/bin/yarnpkg /opt/yarn-*

WORKDIR /app
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 PORT=3000 HOSTNAME=0.0.0.0

COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
COPY --from=builder /app/public ./public

# Usuario node de la imagen base, por número para que Kubernetes compruebe que no es root.
USER 1000
EXPOSE 3000
CMD ["node", "server.js"]
