FROM node:18-alpine

WORKDIR /app

# Cài đặt dependencies
COPY package*.json ./
RUN npm install

# Copy mã nguồn
COPY . .

EXPOSE 3000

# Chạy Next.js ở chế độ development để tiện debug/phát triển
CMD ["npm", "run", "dev"]
