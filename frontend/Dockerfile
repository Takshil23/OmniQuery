FROM node:18.17.1-alpine3.17 AS base

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm ci

# --- Builder ---
FROM base AS builder
COPY . .
RUN npm run build

# --- Runner ---
FROM base AS runner
ENV NODE_ENV=production

# Copy app files from builder stage
COPY --from=builder /app /app

# Create a non-root user
RUN addgroup -S -g 1001 nodejs && \
    adduser -S -u 1001 nextjs
USER nextjs

EXPOSE 3000

CMD ["npm", "start"] 