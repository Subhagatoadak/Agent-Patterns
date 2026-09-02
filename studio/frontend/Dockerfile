# Dev-server image for studio/frontend. This repo's studio is documented as
# a local dev tool (see studio/README.md), so this intentionally runs the
# Vite dev server (hot reload) rather than building+serving a production
# bundle behind nginx - docker-compose.yml bind-mounts ./studio/frontend
# over /app at runtime so edits on the host reload live in the container.

FROM node:20-slim

WORKDIR /app

COPY package.json package-lock.json* ./
RUN npm install

COPY . .

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
