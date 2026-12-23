# Widget Dockerfile
FROM node:20-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy source code
COPY . .

# Build for production
RUN npm run build

# Expose port (not needed for build-only, but kept for flexibility)
EXPOSE 5173

# Default command runs build
CMD ["npm", "run", "build"]