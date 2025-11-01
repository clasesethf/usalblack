# 📁 Dashboard Blackboard Learn - Índice de Archivos

## 🎯 Resumen del Proyecto

Sistema integrado de gestión y generación de cuestionarios para Blackboard Learn de la Universidad del Salvador.

**Versión:** 1.0.0  
**Fecha:** Octubre 2025  
**Tamaño total:** ~113 KB

---

## 📄 Archivos Principales

### 1. **blackboard_dashboard.html** (40 KB)
   - **Descripción:** Aplicación frontend principal
   - **Tecnologías:** HTML5, CSS3, JavaScript (vanilla)
   - **Características:**
     - Dashboard con 3 pestañas (Configuración, Cursos, Generador)
     - Interfaz responsive y moderna
     - Gestión de sesiones OAuth
     - Generador de cuestionarios
     - Sistema de importación a múltiples cursos
   - **Uso:** Abrir en navegador después de iniciar servidor HTTP
   
### 2. **blackboard_proxy_server.py** (13 KB)
   - **Descripción:** Servidor backend proxy en Python/Flask
   - **Tecnologías:** Flask, Flask-CORS, Requests
   - **Características:**
     - Manejo seguro de OAuth 2.0
     - Proxy para todas las llamadas a Blackboard API
     - Gestión de tokens y refresh automático
     - Rate limiting
     - Endpoints RESTful
   - **Uso:** `python blackboard_proxy_server.py`

### 3. **callback.html** (6.2 KB)
   - **Descripción:** Página de callback para OAuth
   - **Función:** Recibe el código de autorización y lo procesa
   - **Uso:** Redireccionamiento automático desde Blackboard

### 4. **install.sh** (6.4 KB)
   - **Descripción:** Script de instalación automatizada
   - **Características:**
     - Instalación interactiva
     - Opción frontend solo o completa
     - Creación de entorno virtual
     - Instalación de dependencias
   - **Uso:** `bash install.sh`

---

## 📚 Documentación

### 5. **README.md** (7.5 KB)
   - **Contenido:**
     - Introducción al proyecto
     - Guía de inicio rápido
     - Instalación paso a paso
     - Instrucciones de uso
     - Troubleshooting
     - FAQ
   - **Para:** Usuarios finales y desarrolladores nuevos

### 6. **GUIA_INTEGRACION_BLACKBOARD.md** (17 KB)
   - **Contenido:**
     - Configuración de Blackboard Developer Portal
     - Implementación de OAuth 2.0
     - Documentación completa de endpoints API
     - Ejemplos de código funcional
     - Mejores prácticas
     - Consideraciones de seguridad
   - **Para:** Desarrolladores que implementarán la integración

### 7. **ARQUITECTURA.md** (21 KB)
   - **Contenido:**
     - Diagramas de arquitectura del sistema
     - Flujos de autenticación e importación
     - Estructura de datos
     - Capas de seguridad
     - Opciones de despliegue
     - Diagramas ASCII detallados
   - **Para:** Arquitectos y desarrolladores senior

---

## ⚙️ Configuración

### 8. **.env.example** (1.4 KB)
   - **Descripción:** Plantilla de configuración
   - **Variables:**
     - `BLACKBOARD_URL`: URL de la instancia de Blackboard
     - `BB_CLIENT_ID`: Application ID de developer portal
     - `BB_CLIENT_SECRET`: Secret de la aplicación
     - `REDIRECT_URI`: URL de callback
     - `SECRET_KEY`: Clave para sesiones
   - **Uso:** Copiar como `.env` y rellenar con tus datos

### 9. **requirements.txt** (69 bytes)
   - **Descripción:** Dependencias de Python
   - **Paquetes:**
     - Flask==3.0.0
     - flask-cors==4.0.0
     - requests==2.31.0
     - python-dotenv==1.0.0
   - **Uso:** `pip install -r requirements.txt`

---

## 🗂️ Estructura Recomendada del Proyecto

```
dashboard-blackboard/
├── blackboard_dashboard.html      # Frontend
├── callback.html                  # OAuth callback
├── blackboard_proxy_server.py     # Backend
├── requirements.txt               # Dependencias Python
├── .env                          # Configuración (crear desde .env.example)
├── .env.example                  # Plantilla de configuración
├── install.sh                    # Script de instalación
│
├── docs/                         # Documentación
│   ├── README.md
│   ├── GUIA_INTEGRACION_BLACKBOARD.md
│   └── ARQUITECTURA.md
│
├── venv/                         # Entorno virtual Python (crear)
│
└── .gitignore                    # Git ignore (crear)
```

---

## 🚀 Guía de Inicio Rápido

### Para Desarrollo Local (Solo Frontend)
```bash
# Abrir terminal en la carpeta del proyecto
python3 -m http.server 8000

# Abrir navegador
http://localhost:8000/blackboard_dashboard.html
```

### Para Producción (Frontend + Backend)
```bash
# Ejecutar script de instalación
bash install.sh

# Seleccionar opción 2 (Frontend + Backend)
# Seguir instrucciones en pantalla
```

---

## 📊 Orden de Lectura Recomendado

### Para Usuarios Finales (Profesores)
1. **README.md** - Entender qué es y cómo usarlo
2. Usar **blackboard_dashboard.html** - La aplicación
3. Consultar **README.md** sección troubleshooting si hay problemas

### Para Administradores TI
1. **README.md** - Visión general
2. **install.sh** - Para instalación rápida
3. **.env.example** - Configurar variables
4. **GUIA_INTEGRACION_BLACKBOARD.md** - Configuración en Blackboard

### Para Desarrolladores
1. **README.md** - Introducción
2. **ARQUITECTURA.md** - Entender la arquitectura
3. **GUIA_INTEGRACION_BLACKBOARD.md** - Detalles técnicos
4. Código fuente en **blackboard_dashboard.html** y **blackboard_proxy_server.py**

---

## 🔗 Flujo de Archivos

```
Usuario
  │
  ├──> blackboard_dashboard.html (Frontend)
  │      │
  │      ├──> Autenticación via callback.html
  │      │
  │      └──> API calls a backend
  │
  └──> blackboard_proxy_server.py (Backend)
         │
         └──> Blackboard Learn REST API
```

---

## ✅ Checklist de Implementación

- [ ] Leer **README.md** completo
- [ ] Registrar aplicación en https://developer.blackboard.com
- [ ] Copiar `.env.example` a `.env` y configurar
- [ ] Ejecutar `bash install.sh` o instalar manualmente
- [ ] Configurar integración en Panel de Admin de Blackboard
- [ ] Probar autenticación
- [ ] Probar carga de cursos
- [ ] Probar generación de cuestionario
- [ ] Probar importación a Blackboard
- [ ] Configurar HTTPS para producción
- [ ] Configurar backups
- [ ] Documentar procedimientos internos

---

## 🛠️ Mantenimiento

### Archivos que NUNCA deben subirse a Git
- `.env` (contiene credenciales)
- `venv/` (entorno virtual)
- `__pycache__/` (cache de Python)
- `*.pyc` (Python compiled)
- `*.log` (archivos de log)

### Archivos que SÍ deben estar en Git
- Todos los archivos de este proyecto
- `.env.example` (plantilla)
- `.gitignore` (reglas de exclusión)

---

## 📞 Soporte y Contacto

**Universidad del Salvador - Departamento TI**
- Email: soporte.ti@usal.edu.ar
- Documentación: Ver archivos .md incluidos
- Blackboard Support: https://help.blackboard.com

---

## 📝 Notas Adicionales

### Compatibilidad
- **Navegadores:** Chrome 90+, Firefox 88+, Edge 90+, Safari 14+
- **Python:** 3.9 o superior
- **Blackboard Learn:** Versión 3900.0.0 o superior
- **Sistema Operativo:** Windows, macOS, Linux

### Limitaciones Conocidas
1. La generación de cuestionarios con IA requiere integración adicional con Claude API
2. Solo funciona con Blackboard Learn (no Blackboard Ultra standalone)
3. Requiere permisos de instructor en los cursos
4. OAuth requiere HTTPS en producción

### Roadmap Futuro
- [ ] Integración completa con Claude API
- [ ] Soporte para más tipos de preguntas
- [ ] Estadísticas avanzadas
- [ ] Modo offline
- [ ] Aplicación móvil
- [ ] Integración con otros LMS

---

**Última actualización:** Octubre 2025  
**Versión del documento:** 1.0
