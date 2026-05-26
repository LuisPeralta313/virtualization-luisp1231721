# Cómo levantar el proyecto

## Requisito previo

Docker Desktop debe estar **corriendo** antes de cualquier comando.

---

## Primera vez (o después de cambiar código)

```bash
docker compose up -d --build
```

`--build` reconstruye las imágenes de backend y frontend. Úsalo siempre que modifiques
archivos en `backend/` o `frontend/`.

## Veces siguientes (sin cambios de código)

```bash
docker compose up -d
```

---

## Verificar que todo está corriendo

```bash
docker ps
```

Debes ver tres contenedores activos:

| Nombre          | Estado esperado       | Puerto expuesto |
|-----------------|-----------------------|-----------------|
| `mongo_db`      | `Up ... (healthy)`    | ninguno         |
| `flask_backend` | `Up ...`              | `5000`          |
| `vue_frontend`  | `Up ...`              | `3000`          |

---

## URLs

| Qué             | URL                              |
|-----------------|----------------------------------|
| Frontend (Vue)  | http://localhost:3000            |
| API REST        | http://localhost:5000/api/items  |
| Health check    | http://localhost:5000/api/health |

---

## Ver logs en tiempo real

```bash
docker compose logs -f               # todos los servicios
docker compose logs -f backend       # solo Flask
docker compose logs -f mongo         # solo MongoDB
docker compose logs -f frontend      # solo Nginx/Vue
```

---

## Apagar el stack

```bash
docker compose down
```

Los datos de MongoDB **persisten** (volumen `projectvirt_mongo_data` intacto).

## Apagar y borrar datos (reset completo)

```bash
docker compose down -v
```

Destruye el volumen. Los datos se pierden. Usar solo si quieres empezar desde cero.

---

## Reconstruir solo un servicio

```bash
docker compose up -d --build backend    # tras cambios en backend/
docker compose up -d --build frontend   # tras cambios en frontend/
```

---

## Orden de arranque (lo gestiona Docker automáticamente)

```
mongo_db  →  flask_backend  →  vue_frontend
```

`flask_backend` espera a que `mongo_db` pase su healthcheck antes de arrancar.
`vue_frontend` espera a que `flask_backend` esté levantado.

---

## Notas importantes

**`VITE_API_URL` se bakea en el bundle al hacer build.**
El frontend queda compilado con `http://localhost:5000` fijo. Si el host o puerto
del backend cambia, hay que reconstruir el frontend:

```bash
docker compose up -d --build frontend
```

**`package-lock.json` es obligatorio para el build del frontend.**
El Dockerfile usa `npm ci`, que requiere ese archivo. Si alguna vez se elimina
o se agregan dependencias nuevas a `package.json`, hay que regenerarlo antes
de hacer `--build`:

```bash
docker run --rm -v "%CD%\frontend:/app" -w /app node:20-alpine npm install
```

*(Ejecutar desde la raíz del proyecto en PowerShell o CMD.)*

---

## Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| Build falla con `npm ci` error | Falta `package-lock.json` | Regenerar lockfile (ver arriba) |
| Frontend carga pero la API no responde | `flask_backend` no arrancó | `docker compose logs -f backend` |
| `mongo_db` nunca llega a `healthy` | Docker sin recursos suficientes | Aumentar memoria en Docker Desktop |
| Cambios en código no se reflejan | Se olvidó `--build` | `docker compose up -d --build` |
