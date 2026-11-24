# Build Stage
FROM node:20-alpine AS build

WORKDIR /app
COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

# Production Stage: Debian-based Nginx as required by manual
FROM nginx:stable

# Copy custom Nginx configuration
COPY ./nginx-docker.conf /etc/nginx/conf.d/default.conf

# Copy production build assets
COPY --from=build /app/dist /var/www/app

EXPOSE 80 443

CMD ["nginx", "-g", "daemon off;"]
