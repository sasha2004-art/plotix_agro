# ---------- Этап сборки ----------
FROM node:20-alpine AS build
WORKDIR /app

# Аргументы сборки — вшиваются в статику Vite
# baseURL должен быть пустым, т.к. пути уже содержат /api/v1 и Nginx стоит на том же домене
ARG VITE_API_BASE_URL=
ARG VITE_WS_URL=/ws
ARG VITE_MAPBOX_ACCESS_TOKEN
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
ENV VITE_WS_URL=$VITE_WS_URL
ENV VITE_MAPBOX_ACCESS_TOKEN=$VITE_MAPBOX_ACCESS_TOKEN

COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# ---------- Этап раздачи ----------
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
