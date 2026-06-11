FROM node:22-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci --no-audit --no-fund

ARG VITE_CHAINLIT_SERVER_URL=http://localhost:8000/chainlit
ARG VITE_CHAINLIT_AUTH_URL=http://localhost:8000/custom-auth
ENV VITE_CHAINLIT_SERVER_URL=$VITE_CHAINLIT_SERVER_URL \
    VITE_CHAINLIT_AUTH_URL=$VITE_CHAINLIT_AUTH_URL

COPY . .
RUN npm run build

FROM nginx:1.27-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
