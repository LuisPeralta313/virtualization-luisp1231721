# Bitácora del Proyecto — Virtualización 2026

**Alumno:** Luis Peralta | **Carné:** 1231721  
**Curso:** Virtualización — Proyecto Final

---

## Estado actual: PREPARACIÓN GCP COMPLETA — listo para Git y nube ✓

Stack corriendo en Docker con reverse proxy. El frontend ahora actúa como punto de entrada único:
el browser solo habla con nginx en :3000, que enruta `/api/*` internamente al backend.
Kubernetes YAMLs actualizados y cloud-ready para GKE.

---

## Resumen por fase

### Fase I — MongoDB ✓ (2026-05-12)
- Imagen `mongo:7.0`, red interna `virt_network`, volumen persistente `mongo_data`
- Credenciales en `.env`, healthcheck activo
- Verificado: autenticación, persistencia tras reinicio del contenedor

### Fase II — Backend Flask ✓ (2026-05-13 → refactorizado 2026-05-25)
- API REST bajo `/api`, 5 endpoints CRUD sobre colección `matches`
- Schema CS2: `{ _id, date, map, team, kills, deaths, assists, rating, result, notes, createdAt, updatedAt }`
- Validación estricta de campos (tipo, rango, valores permitidos), errores 400/404/500
- CORS configurado para `http://localhost:3000`

### Fase III — Frontend Vue ✓ (2026-05-13 → refactorizado 2026-05-26)
- Vue 3 + Vite, build multi-stage (node → nginx), servido en puerto 3000
- Dark mode, paleta CS2 (acento dorado #f5b300, CT azul, T naranja, W verde, L rojo)
- Cards con `<img object-fit:cover>` + overlay oscuro, badges de equipo y resultado
- Grid responsive (auto-fill, minmax 280px), mobile-first
- Componentes: `App.vue`, `MatchCard.vue`, `MatchForm.vue`, `api.js`, `data/maps.js`
- Imágenes: `import.meta.glob` detecta automáticamente cualquier imagen en `assets/maps/`
- Fallback elegante cuando no hay imagen: fondo gris con nombre del mapa en tipografía grande
- Verificado: CRUD completo en UI funcionando, rebuild Docker OK

### Preparación GCP — Cloud-ready ✓ (2026-05-26)
- Reverse proxy en nginx: el browser solo llama a `/api/*` en el mismo origen (port 3000);
  nginx hace `proxy_pass` a `http://backend:5000/api/`. Funciona idéntico en Docker Compose y en K8s
  porque ambos usan el nombre de servicio `backend` para la resolución interna.
- `VITE_API_URL` eliminado: ya no se bakea ningún host en el JS bundle. `api.js` usa `BASE = ''`
  (paths relativos). El build del frontend ya no necesita parámetros de entorno en tiempo de build.
- Puerto 5000 del backend comentado en `docker-compose.yml`: el backend no está expuesto al host.
  Queda como comentario documentado para debug local con curl si se necesita.
- Kubernetes YAMLs actualizados para GKE:
  - Imágenes como placeholders `REPLACE_WITH_ARTIFACT_REGISTRY_URL/…:1.0` (no más `localhost:5000`)
  - Service frontend: `type: LoadBalancer` (IP pública en GKE)
  - Services backend y MongoDB: `type: ClusterIP` (internos, no expuestos)
  - PVC MongoDB: `5Gi` (antes `1Gi`)
  - Secret `02-secret.yaml`: credenciales reemplazadas por placeholders base64 con instrucción `kubectl create secret`
  - ConfigMap `01-configmap.yaml`: `CORS_ORIGINS` con placeholder para IP externa del LoadBalancer
- `.gitignore` expandido: `node_modules/`, `__pycache__/`, `*.pyc`, `frontend/dist/`, `.DS_Store`, `Thumbs.db`, `.claude/`
- `README.md` creado en la raíz con descripción del proyecto, stack, diagrama de arquitectura, guía de arranque local y sección de deploy en GCP

---

## Tema final: CS2 Match Tracker

**Descripción:** Aplicación para registrar y visualizar partidas personales de CS2.

**Schema `matches`:**
```json
{
  "_id":       "ObjectId",
  "date":      "YYYY-MM-DD (requerido)",
  "map":       "dust2 | mirage | inferno | nuke | ancient | anubis | train",
  "team":      "CT | T",
  "kills":     "int >= 0",
  "deaths":    "int >= 0",
  "assists":   "int >= 0",
  "rating":    "float >= 0  (típico: 0.0 – 2.5)",
  "result":    "W | L",
  "notes":     "string opcional",
  "createdAt": "ISO datetime",
  "updatedAt": "ISO datetime"
}
```

**Endpoints:**
- `GET    /api/health`
- `GET    /api/matches`        ← ordenado por date DESC
- `GET    /api/matches/<id>`
- `POST   /api/matches`        ← validación completa
- `PUT    /api/matches/<id>`   ← validación parcial
- `DELETE /api/matches/<id>`

---

## Arquitectura de red actual

```
Browser (host)
     │
     ▼  :3000
[nginx — vue_frontend]
     │
     ├── /          → dist/ (SPA estático)
     └── /api/*     → proxy_pass → http://backend:5000/api/
                              │
                              ▼  (red interna virt_network)
                       [Flask — flask_backend :5000]
                              │
                              ▼
                       [MongoDB — mongo_db :27017]
                         (sin puerto expuesto)
```

---

## Estructura de archivos

```
ProjectVirt/
├── docker-compose.yml
├── .env                        ← credenciales reales (NO subir a git)
├── .env.example
├── .gitignore
├── README.md                   ← documentación pública del proyecto
├── LEVANTAR.md
├── BITACORA.md
├── backend/
│   ├── Dockerfile
│   ├── app.py                  ← Flask API — colección matches
│   ├── requirements.txt
│   └── .dockerignore
├── frontend/
│   ├── Dockerfile              ← multi-stage: build sin VITE_API_URL
│   ├── package.json
│   ├── package-lock.json       ← NO borrar
│   ├── vite.config.js
│   ├── index.html
│   ├── nginx.conf              ← SPA + reverse proxy /api/ → backend:5000
│   ├── .dockerignore
│   └── src/
│       ├── main.js
│       ├── App.vue             ← raíz: layout + lógica principal
│       ├── api.js              ← fetch helpers, BASE = '' (paths relativos)
│       ├── data/
│       │   └── maps.js         ← lista de 7 mapas con slug y nombre
│       ├── components/
│       │   ├── MatchCard.vue
│       │   └── MatchForm.vue
│       └── assets/
│           └── maps/           ← imágenes de mapas (jpg/jpeg)
├── k8s/                        ← manifiestos Kubernetes cloud-ready
│   ├── 01-configmap.yaml       ← CORS_ORIGINS placeholder para GKE
│   ├── 02-secret.yaml          ← instrucciones kubectl create secret
│   ├── 03-mongodb.yaml         ← PVC 5Gi, ClusterIP
│   ├── 04-backend.yaml         ← imagen placeholder AR, ClusterIP
│   ├── 05-frontend.yaml        ← imagen placeholder AR, LoadBalancer
│   └── kustomization.yaml
└── database/
```

---

## Decisiones técnicas tomadas

| Decisión | Valor | Motivo |
|---|---|---|
| Imagen MongoDB | `mongo:7.0` | Versión fija, LTS estable |
| Puerto MongoDB | No expuesto | Seguridad: solo accesible internamente |
| Imagen Python | `python:3.12-slim` | Versión fija, imagen ligera |
| Imagen Node (build) | `node:20-alpine` | Versión fija LTS |
| Imagen Nginx (serve) | `nginx:1.27-alpine` | Versión fija, imagen mínima |
| `VITE_API_URL` | Eliminado | Reemplazado por reverse proxy; el bundle ya no depende del host |
| `api.js BASE` | `''` (string vacío) | Paths relativos — funciona en cualquier host/puerto sin rebuild |
| Reverse proxy | `nginx location /api/` → `backend:5000` | Mismo nombre de servicio en Compose y K8s; browser nunca ve el puerto del backend |
| Puerto backend (host) | Comentado en Compose | Todo va por nginx; se deja comentado como opción de debug |
| Colección MongoDB | `matches` | Tema final CS2 Match Tracker |
| Schema | CS2 (date, map, team, K/D/A, rating, result, notes) | Datos reales de partidas |
| Imágenes de mapa | `import.meta.glob` en `assets/maps/` | Detección automática, fallback si no hay imagen |
| Dark mode | Fondo `#111`, acento `#f5b300` | Estética CS2 |
| Credenciales | Solo en `.env` | Nunca hardcoded ni en el compose |
| `npm ci` en Dockerfile | Requiere `package-lock.json` | Reproducibilidad del build |
| K8s Service frontend | `LoadBalancer` | IP pública en GKE para acceso externo |
| K8s Services backend/DB | `ClusterIP` | Internos, no expuestos al exterior |
| K8s PVC MongoDB | `5Gi` | Espacio razonable para partidas + overhead de MongoDB |
| K8s Secret | Placeholders + instrucción `kubectl create secret` | Nunca subir credenciales al repo |

---

## Pendiente / próximos pasos

- [x] ~~Definir el **tema real** del proyecto~~ ← CS2 Match Tracker ✓
- [x] ~~Renombrar colección `items` → `matches`~~ ✓
- [x] ~~Ajustar campos del schema~~ ✓
- [x] ~~Verificar CRUD con datos CS2 reales~~ ✓ (2026-05-26)
- [x] ~~Imágenes de mapas en `assets/maps/`~~ ✓ (2026-05-26)
- [x] ~~Reverse proxy nginx + paths relativos en api.js~~ ✓ (2026-05-26)
- [x] ~~K8s YAMLs cloud-ready para GKE~~ ✓ (2026-05-26)
- [x] ~~README.md + .gitignore completo~~ ✓ (2026-05-26)
- [ ] **Inicializar Git** y hacer primer commit (`git init` + `git add` + `git commit`)
- [ ] **Google Cloud** — crear proyecto GCP, Artifact Registry, cluster GKE, push de imágenes, apply YAMLs

---

## Referencia rápida de comandos

```bash
# Levantar (primera vez o tras cambios de código)
docker compose up -d --build

# Levantar (sin cambios)
docker compose up -d

# Ver estado
docker ps

# Ver logs
docker compose logs -f backend
docker compose logs -f frontend

# Bajar (datos persisten)
docker compose down

# Bajar y borrar datos
docker compose down -v
```

**URLs activas (local):**
- Frontend + API (proxy): http://localhost:3000
- Health vía proxy:       http://localhost:3000/api/health
- Backend directo (debug, descomentar puerto en compose): http://localhost:5000/api/health
