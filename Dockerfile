FROM node:22-alpine AS frontend-build

WORKDIR /build
COPY package*.json ./
RUN npm install

COPY index.html vite.config.mjs ./
COPY src ./src
RUN npm run build

FROM node:22-alpine

ENV NODE_ENV=production
WORKDIR /app

COPY package*.json ./
RUN npm install --omit=dev

COPY server.js ./
COPY --from=frontend-build /build/dist ./dist

EXPOSE 3000
CMD ["node", "server.js"]
