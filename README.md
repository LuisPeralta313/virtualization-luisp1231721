# CS2 Match Tracker — Proyecto Final Virtualización

**Autor:** Luis Peralta · Carné 1231721 · Universidad Rafael Landívar  
**Curso:** Virtualización · Primer Semestre 2026

Aplicación web para registrar y consultar partidas de CS2. Permite llevar historial de mapas, resultados, kills, deaths, assists y rating por partida, con persistencia en MongoDB.

## Stack

| Capa | Tecnología |
|------|-----------|
| Frontend | Vue 3 + Vite, servido por nginx |
| Backend | Python 3.12 + Flask, API REST |
| Base de datos | MongoDB 7.0 |
| Contenedores | Docker + Docker Compose |
| Orquestación | Kubernetes (YAMLs en `k8s/`) |
| Nube objetivo | Google Cloud Platform (GKE) |

## Arquitectura

```
Browser
   │
   ▼
[nginx :80]  ──── /          ──→  dist/ (SPA Vue)
(frontend)   ──── /api/*     ──→  proxy_pass → backend:5000
                                       │
                                       ▼
                                 [Flask :5000]
                                       │
                                       ▼
                                 [MongoDB :27017]
                                  (red interna,
                                 no expuesto al exterior)
```

El frontend actúa como reverse proxy: el browser solo habla con nginx en el puerto 80/443. El backend y MongoDB nunca están expuestos públicamente.

## Levantar local (Docker Compose)

Ver guía completa: [LEVANTAR.md](LEVANTAR.md)

```bash
# Primera vez
docker compose up -d --build

# Acceder en: http://localhost:3000

# Parar
docker compose down

# Parar y borrar datos
docker compose down -v
```

## Deploy en GCP (GKE)

Los manifiestos de Kubernetes están en `k8s/`. Antes de aplicarlos en GCP:

1. **Construir y subir imágenes** a Artifact Registry:
   ```bash
   docker build -t REGION-docker.pkg.dev/PROJECT_ID/REPO/backend:1.0 ./backend
   docker build -t REGION-docker.pkg.dev/PROJECT_ID/REPO/frontend:1.0 ./frontend
   docker push REGION-docker.pkg.dev/PROJECT_ID/REPO/backend:1.0
   docker push REGION-docker.pkg.dev/PROJECT_ID/REPO/frontend:1.0
   ```

2. **Reemplazar placeholders** en los YAMLs:
   - `REPLACE_WITH_ARTIFACT_REGISTRY_URL` en `04-backend.yaml` y `05-frontend.yaml`
   - Crear el Secret de Mongo (ver instrucciones en `k8s/02-secret.yaml`)

3. **Aplicar manifiestos**:
   ```bash
   kubectl apply -f k8s/
   ```

4. **Obtener IP pública** del frontend:
   ```bash
   kubectl get svc frontend
   ```
   Actualizar `CORS_ORIGINS` en `k8s/01-configmap.yaml` con esa IP y re-aplicar.

## Estructura del proyecto

```
ProjectVirt/
├── docker-compose.yml
├── .env.example          ← plantilla de variables de entorno
├── LEVANTAR.md           ← guía de arranque local
├── BITACORA.md           ← registro de decisiones técnicas
├── backend/
│   ├── Dockerfile
│   ├── app.py            ← API REST Flask (/api/matches, /api/health)
│   └── requirements.txt
├── frontend/
│   ├── Dockerfile        ← multi-stage: node build + nginx serve
│   ├── nginx.conf        ← SPA + reverse proxy a /api/
│   └── src/
│       ├── App.vue
│       ├── api.js
│       └── components/
├── k8s/                  ← manifiestos Kubernetes para GKE
│   ├── 01-configmap.yaml
│   ├── 02-secret.yaml
│   ├── 03-mongodb.yaml
│   ├── 04-backend.yaml
│   └── 05-frontend.yaml
└── database/
```

---

*Proyecto académico — Universidad Rafael Landívar, 2026*
