FROM node:20-alpine

WORKDIR /app

COPY package.json /app/
RUN npm install

COPY src /app/src
COPY next.config.js tsconfig.json next-env.d.ts /app/

EXPOSE 3000

CMD ["npm", "run", "dev", "--", "-H", "0.0.0.0", "-p", "3000"]
