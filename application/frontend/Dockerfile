# Frontend Dockerfile for Simple LMS React Application
FROM node:20-alpine

# Set environment variables
ENV NODE_ENV=development

# Set work directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy project files
COPY . .

# Create non-root user
RUN addgroup -S react && \
    adduser -S -G react react && \
    chown -R react:react /app

# Switch to non-root user
USER react

# Expose port
EXPOSE 3000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:3000 || exit 1

# Default command (can be overridden in docker-compose.yml)
CMD ["npm", "start"]
