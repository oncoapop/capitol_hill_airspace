# High-performance, ultra-lightweight web server (<18MB)
FROM nginx:alpine

# Copy custom nginx configuration with security headers & gzip compression
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy static assets into nginx webroot
COPY public /usr/share/nginx/html

EXPOSE 8080

CMD ["nginx", "-g", "daemon off;"]
