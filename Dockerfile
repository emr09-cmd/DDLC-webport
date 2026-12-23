FROM node:22-alpine
WORKDIR /app
COPY server.js package.json ./
COPY public ./public
# data/game.zip and password.txt are NOT baked into the image: mount them at run time
VOLUME /app/data
ENV PORT=8042
EXPOSE 8042
CMD ["node","server.js"]
