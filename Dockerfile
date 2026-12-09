FROM node:22 AS ui
WORKDIR /app/frontend
COPY frontend/ .
RUN npm install && npm run build
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
COPY --from=ui /app/frontend/dist /app/frontend/dist
EXPOSE 8016
CMD ["python","-m","uvicorn","backend.main:app","--host","0.0.0.0","--port","8016"]
