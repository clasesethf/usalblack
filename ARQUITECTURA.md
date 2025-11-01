# Arquitectura del Sistema Dashboard Blackboard

## 📐 Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                         USUARIO PROFESOR                         │
│                     (Navegador Web Chrome)                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTPS
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   FRONTEND (blackboard_dashboard.html)           │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ Configuración│  │  Mis Cursos  │  │  Generador   │         │
│  │   OAuth      │  │   Dashboard  │  │ Cuestionarios│         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│                                                                  │
│  Funciones:                                                     │
│  • Interfaz de usuario responsive                              │
│  • Gestión de sesiones y tokens                                │
│  • Visualización de cursos                                     │
│  • Carga de PDFs                                               │
│  • Generación de cuestionarios                                 │
│  • Descarga de ZIP para Blackboard                             │
│  • Selección de cursos para importar                           │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTP/HTTPS (REST API)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              BACKEND PROXY (blackboard_proxy_server.py)          │
├─────────────────────────────────────────────────────────────────┤
│  Endpoints:                                                     │
│  • POST /api/auth/login       - Iniciar OAuth                  │
│  • GET  /callback             - Callback OAuth                 │
│  • POST /api/auth/refresh     - Refrescar tokens               │
│  • GET  /api/courses          - Obtener cursos                 │
│  • POST /api/upload           - Subir archivos                 │
│  • POST /api/courses/{id}/qti/imports - Importar quizzes       │
│  • *    /api/proxy            - Proxy genérico                 │
│                                                                  │
│  Funciones:                                                     │
│  • Manejo seguro de OAuth 2.0                                  │
│  • Almacenamiento de tokens                                    │
│  • Refresh automático de tokens                                │
│  • Proxy de todas las llamadas a Blackboard                    │
│  • Validación de sesiones                                      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTPS (OAuth 2.0 + REST API)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│               BLACKBOARD LEARN REST API                          │
│                  (virtual.usal.edu.ar)                           │
├─────────────────────────────────────────────────────────────────┤
│  Endpoints utilizados:                                          │
│  • /learn/api/public/v1/oauth2/authorizationcode               │
│  • /learn/api/public/v1/oauth2/token                           │
│  • /learn/api/public/v1/courses                                │
│  • /learn/api/public/v1/courses/{id}/users                     │
│  • /learn/api/public/v1/uploads                                │
│  • /learn/api/public/v1/courses/{id}/qti/imports               │
│  • /learn/api/public/v1/courses/{id}/contents/createAssessment │
└─────────────────────────────────────────────────────────────────┘
```

## 🔄 Flujo de Autenticación OAuth 2.0

```
USUARIO                  FRONTEND              BACKEND PROXY         BLACKBOARD LEARN
  │                         │                        │                      │
  │ 1. Click "Conectar"     │                        │                      │
  ├────────────────────────>│                        │                      │
  │                         │ 2. GET /api/auth/login │                      │
  │                         ├───────────────────────>│                      │
  │                         │                        │ 3. Retorna auth_url  │
  │                         │<───────────────────────┤                      │
  │ 4. Abre ventana OAuth   │                        │                      │
  ├────────────────────────>│                        │                      │
  │                         │                        │                      │
  │                    5. Redirige a Blackboard      │                      │
  ├──────────────────────────────────────────────────┴─────────────────────>│
  │                         │                        │                      │
  │ 6. Login en Blackboard  │                        │                      │
  ├──────────────────────────────────────────────────┴─────────────────────>│
  │                         │                        │                      │
  │                    7. Autoriza aplicación        │                      │
  ├──────────────────────────────────────────────────┴─────────────────────>│
  │                         │                        │                      │
  │                    8. Redirect con code          │                      │
  │<─────────────────────────────────────────────────┬─────────────────────┤
  │                         │                        │                      │
  │ 9. Callback page recibe │                        │                      │
  │    code y lo envía      │                        │                      │
  ├────────────────────────>│                        │                      │
  │                         │10. POST code al backend│                      │
  │                         ├───────────────────────>│                      │
  │                         │                        │11. POST /oauth2/token│
  │                         │                        ├─────────────────────>│
  │                         │                        │                      │
  │                         │                        │12. Retorna tokens    │
  │                         │                        │<─────────────────────┤
  │                         │ 13. Retorna session_id │                      │
  │                         │<───────────────────────┤                      │
  │ 14. Guarda session_id   │                        │                      │
  │<────────────────────────┤                        │                      │
  │                         │                        │                      │
  │ 15. ¡Conectado!         │                        │                      │
  │                         │                        │                      │
```

## 📤 Flujo de Importación de Cuestionario

```
USUARIO              FRONTEND           BACKEND PROXY        BLACKBOARD LEARN
  │                     │                     │                     │
  │ 1. Sube PDF         │                     │                     │
  ├────────────────────>│                     │                     │
  │                     │                     │                     │
  │ 2. Click "Generar"  │                     │                     │
  ├────────────────────>│                     │                     │
  │                     │                     │                     │
  │ 3. Genera preguntas │                     │                     │
  │    con IA (Claude)  │                     │                     │
  │                     │                     │                     │
  │ 4. Crea XML/ZIP     │                     │                     │
  │    formato BB       │                     │                     │
  │                     │                     │                     │
  │ 5. Click "Importar" │                     │                     │
  ├────────────────────>│                     │                     │
  │                     │ 6. POST /api/upload │                     │
  │                     │    (envia ZIP)      │                     │
  │                     ├────────────────────>│                     │
  │                     │                     │ 7. POST /uploads    │
  │                     │                     ├────────────────────>│
  │                     │                     │                     │
  │                     │                     │ 8. Retorna upload_id│
  │                     │                     │<────────────────────┤
  │                     │ 9. Retorna upload_id│                     │
  │                     │<────────────────────┤                     │
  │                     │                     │                     │
  │                     │10. POST /qti/imports│                     │
  │                     │    (para cada curso)│                     │
  │                     ├────────────────────>│                     │
  │                     │                     │11. POST qti/imports │
  │                     │                     ├────────────────────>│
  │                     │                     │                     │
  │                     │                     │12. Importa preguntas│
  │                     │                     │    al curso         │
  │                     │                     │                     │
  │                     │                     │13. Retorna pool_id  │
  │                     │                     │<────────────────────┤
  │                     │14. Retorna resultado│                     │
  │                     │<────────────────────┤                     │
  │ 15. Muestra éxito   │                     │                     │
  │<────────────────────┤                     │                     │
  │                     │                     │                     │
```

## 🗄️ Estructura de Datos

### Token Cache (Backend)
```python
{
    "session_id": {
        "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
        "refresh_token": "RT_abc123...",
        "expires_at": datetime(2025, 10, 18, 16, 30)
    }
}
```

### Curso (Frontend)
```javascript
{
    "id": "_12345_1",
    "courseId": "MATH101",
    "name": "Matemática I",
    "description": "Curso de matemática básica",
    "enrollmentCount": 45,
    "ultraStatus": "Ultra"
}
```

### Pregunta (Frontend)
```javascript
{
    "id": "q1",
    "text": "¿Cuál es la capital de Argentina?",
    "answers": [
        { "id": "q1_a1", "text": "Buenos Aires", "position": 1 },
        { "id": "q1_a2", "text": "Córdoba", "position": 2 },
        { "id": "q1_a3", "text": "Rosario", "position": 3 },
        { "id": "q1_a4", "text": "Mendoza", "position": 4 }
    ],
    "correctAnswers": ["q1_a1"]
}
```

## 🔒 Seguridad - Capas de Protección

```
┌────────────────────────────────────────────────────┐
│ CAPA 1: FRONTEND                                   │
│ • No expone credenciales                           │
│ • Tokens en sessionStorage (no persistente)        │
│ • Validación de entrada                            │
│ • HTTPS obligatorio en producción                  │
└────────────────────────────────────────────────────┘
                      ▼
┌────────────────────────────────────────────────────┐
│ CAPA 2: BACKEND PROXY                              │
│ • Almacena CLIENT_SECRET de forma segura          │
│ • Valida todas las sesiones                        │
│ • Refresh automático de tokens                     │
│ • Rate limiting                                     │
│ • CORS configurado correctamente                   │
└────────────────────────────────────────────────────┘
                      ▼
┌────────────────────────────────────────────────────┐
│ CAPA 3: OAUTH 2.0                                  │
│ • Three-legged OAuth                               │
│ • Tokens con expiración                            │
│ • Scopes limitados (read, write)                   │
└────────────────────────────────────────────────────┘
                      ▼
┌────────────────────────────────────────────────────┐
│ CAPA 4: BLACKBOARD LEARN                           │
│ • Permisos basados en roles                        │
│ • Validación de acceso a recursos                  │
│ • Auditoría de acciones                            │
└────────────────────────────────────────────────────┘
```

## 📦 Formato del Paquete ZIP para Blackboard

```
cuestionario_blackboard.zip
│
├── imsmanifest.xml          # Manifiesto IMS QTI
│   └── Define el paquete como assessment/x-bb-pool
│
└── res00001.dat             # Archivo de recursos XML
    └── Contiene todas las preguntas en formato Blackboard
        ├── POOL (contenedor principal)
        ├── QUESTIONLIST (lista de preguntas)
        └── QUESTION_MULTIPLECHOICE (cada pregunta)
            ├── BODY (texto de la pregunta)
            ├── ANSWER (opciones)
            └── GRADABLE (respuestas correctas)
```

## 🚀 Despliegue en Producción

### Opción 1: Servidor VPS/Cloud

```
┌─────────────────────────────────────┐
│  Servidor (Ubuntu/Debian)           │
│  ────────────────────────────        │
│  • Nginx (Proxy reverso)            │
│  • Python 3.9+                      │
│  • Gunicorn (WSGI server)           │
│  • Supervisor (Process manager)     │
│  • Let's Encrypt (SSL/TLS)          │
└─────────────────────────────────────┘
```

### Opción 2: Docker

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "blackboard_proxy_server:app"]
```

### Opción 3: Serverless (AWS Lambda + API Gateway)

```
Frontend (S3 + CloudFront)
    ↓
API Gateway
    ↓
Lambda Functions
    ↓
Blackboard Learn API
```

## 📊 Monitoreo y Logs

```
Backend Logs:
├── /logs/access.log        # Accesos HTTP
├── /logs/error.log         # Errores de aplicación
├── /logs/oauth.log         # Eventos de autenticación
└── /logs/blackboard.log    # Llamadas a Blackboard API

Frontend Logs:
└── Browser Console         # Errores JavaScript
```

## 🔄 Ciclo de Vida de Token

```
Token creado (1 hora validez)
    │
    ▼
Usuario hace petición
    │
    ├─> Token válido ──> Petición exitosa
    │
    └─> Token expirado
            │
            ▼
        Usa refresh_token
            │
            ├─> Éxito ──> Nuevo access_token
            │
            └─> Fallo ──> Re-autenticar usuario
```

## 💾 Almacenamiento

```
Frontend (sessionStorage):
├── bb_session_id           # ID de sesión
└── bb_last_courses         # Cache de cursos (opcional)

Backend (memoria/Redis):
├── token_cache             # Tokens por sesión
│   └── {session_id}
│       ├── access_token
│       ├── refresh_token
│       └── expires_at
└── rate_limits             # Límites de tasa
    └── {session_id}: count
```

---

**Nota:** Este es un diagrama de arquitectura de alto nivel. 
Para detalles de implementación, consulta la GUIA_INTEGRACION_BLACKBOARD.md
