# Dashboard Blackboard Learn - Generador de Cuestionarios con IA

## 🎯 Descripción

Sistema integrado que combina:
- ✨ Generación automática de cuestionarios desde PDFs usando IA
- 📚 Dashboard para ver y gestionar tus cursos de Blackboard
- 📤 Importación directa de cuestionarios a Blackboard Learn
- 🔐 Integración segura con la API REST de Blackboard

## 📦 Contenido del Paquete

```
├── blackboard_dashboard.html          # Dashboard principal (Frontend)
├── blackboard_proxy_server.py         # Servidor proxy (Backend opcional)
├── requirements.txt                   # Dependencias de Python
├── .env.example                       # Configuración de ejemplo
├── GUIA_INTEGRACION_BLACKBOARD.md    # Guía completa de integración
└── README.md                          # Este archivo
```

## 🚀 Inicio Rápido

### Opción 1: Solo Frontend (Desarrollo/Prueba)

1. **Abrir el dashboard:**
   ```bash
   # Simplemente abre el archivo en tu navegador
   open blackboard_dashboard.html
   ```

2. **Configurar conexión:**
   - Ve a la pestaña "⚙️ Configuración"
   - Ingresa la URL de Blackboard: `https://virtual.usal.edu.ar`
   - Ingresa tus credenciales
   - Click en "Conectar con Blackboard"

3. **Generar cuestionario:**
   - Ve a "✏️ Generar Cuestionario"
   - Sube un PDF
   - Configura opciones
   - Click en "Generar con IA"

**Nota:** En esta modalidad solo funciona localmente. Para producción necesitas el backend.

### Opción 2: Con Backend Proxy (Recomendado para Producción)

#### Paso 1: Registrar tu aplicación en Blackboard

1. Ve a https://developer.blackboard.com/portal/
2. Regístrate y crea una cuenta
3. Crea una nueva aplicación:
   - Name: "Dashboard USAL Cuestionarios"
   - Domain: `localhost` (desarrollo) o tu dominio (producción)
4. Anota tu **Application ID** y **Secret**

#### Paso 2: Configurar el backend

1. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configurar variables de entorno:**
   ```bash
   cp .env.example .env
   nano .env  # Edita con tus credenciales
   ```
   
   Rellena:
   ```
   BLACKBOARD_URL=https://virtual.usal.edu.ar
   BB_CLIENT_ID=tu-application-id
   BB_CLIENT_SECRET=tu-secret
   ```

3. **Iniciar el servidor:**
   ```bash
   python blackboard_proxy_server.py
   ```
   
   El servidor se iniciará en `http://localhost:5000`

#### Paso 3: Configurar el frontend

1. **Edita `blackboard_dashboard.html`:**
   
   Busca las líneas con `TU_APPLICATION_ID` y actualiza:
   ```javascript
   const API_BASE_URL = 'http://localhost:5000/api';
   const CLIENT_ID = 'tu-application-id'; // El mismo del backend
   ```

2. **Servir el frontend:**
   ```bash
   # Usando Python
   python -m http.server 8000
   
   # O usando Node.js
   npx http-server -p 8000
   ```

3. **Abrir en navegador:**
   ```
   http://localhost:8000/blackboard_dashboard.html
   ```

#### Paso 4: Configurar en Blackboard (Administrador)

Tu administrador de Blackboard debe:

1. Ir a **Panel del Administrador** → **Integraciones** → **REST API Integrations**
2. Click en "Create Integration"
3. Ingresar el Application ID
4. Configurar:
   - **End User Access:** Yes
   - **Authorized to Act as User:** Yes

## 🎓 Uso del Sistema

### 1. Conectar con Blackboard

1. Abre el dashboard
2. Ve a "⚙️ Configuración"
3. Click en "Conectar con Blackboard"
4. Autoriza la aplicación en la ventana que se abre
5. ¡Listo! Ya estás conectado

### 2. Ver tus Cursos

1. Ve a "📚 Mis Cursos"
2. Click en "Cargar Mis Cursos"
3. Verás todos los cursos donde eres profesor

### 3. Generar Cuestionario

1. Ve a "✏️ Generar Cuestionario"
2. Selecciona el tipo de preguntas
3. Define el número de preguntas
4. Sube tu PDF
5. Click en "Generar Cuestionario con IA"
6. Espera 1-2 minutos

### 4. Descargar o Importar

Una vez generado el cuestionario:

**Opción A - Descargar:**
- `.txt`: Para revisión
- `.zip`: Para importar manualmente en Blackboard

**Opción B - Importar Automáticamente:**
1. Click en "Importar a mis Cursos"
2. Selecciona los cursos de destino
3. Click en "Importar"
4. ¡Listo! El cuestionario ya está en Blackboard

## 🔧 Configuración Avanzada

### Variables de Entorno (.env)

```bash
# URL de Blackboard
BLACKBOARD_URL=https://virtual.usal.edu.ar

# Credenciales OAuth (del Developer Portal)
BB_CLIENT_ID=abc123xyz
BB_CLIENT_SECRET=supersecretkey

# URLs de redirección
REDIRECT_URI=http://localhost:5000/callback
FRONTEND_URL=http://localhost:8000

# Seguridad
SECRET_KEY=genera-una-clave-aleatoria-aqui

# Servidor
PORT=5000
DEBUG=True
```

### Generar SECRET_KEY segura

```bash
python -c "import os; print(os.urandom(24).hex())"
```

## 📝 Funcionalidades

### ✅ Implementado

- ✨ Interfaz de usuario moderna y responsive
- 🔐 Autenticación con Blackboard Learn
- 📚 Visualización de cursos del profesor
- 📄 Carga de archivos PDF
- 🤖 Generación de cuestionarios con IA (estructura lista)
- 💾 Descarga en formato .txt
- 📦 Exportación en formato ZIP para Blackboard
- 📤 Panel de importación a múltiples cursos
- 🔄 Sistema de sesiones y tokens

### 🚧 Por Implementar

- 🤖 Integración real con Claude API para generación de preguntas
- 📊 Estadísticas de uso
- 📝 Historial de cuestionarios generados
- 🎨 Plantillas personalizables
- 🔍 Vista previa mejorada con renderizado
- ✏️ Edición de preguntas antes de importar
- 📈 Analytics de desempeño de estudiantes

## 🐛 Solución de Problemas

### Error: "CORS policy"

**Causa:** El navegador bloquea peticiones cross-origin.

**Solución:**
1. Usa el servidor proxy backend
2. O sirve el HTML desde el mismo servidor que la API

### Error: "Unauthorized" al cargar cursos

**Causa:** Token expirado o inválido.

**Solución:**
1. Desconecta y vuelve a conectar
2. Verifica que el Application ID esté registrado en Blackboard
3. Confirma que el administrador configuró la integración

### Error: No se cargan los cursos

**Causa:** Posiblemente no tienes rol de instructor en ningún curso.

**Solución:**
1. Verifica tus roles en Blackboard
2. Prueba con una cuenta que sea instructor
3. Revisa los logs del servidor backend

### El cuestionario no se genera

**Causa:** La API de IA no está configurada o hay error en el PDF.

**Solución:**
1. Verifica que el PDF no esté corrupto
2. Asegúrate de que el PDF tenga texto extraíble
3. Revisa los logs de la consola del navegador

## 📚 Recursos

- **Documentación completa:** Ver `GUIA_INTEGRACION_BLACKBOARD.md`
- **Blackboard Developer Portal:** https://developer.blackboard.com
- **API Documentation:** https://docs.anthology.com/docs/blackboard/rest-apis
- **Soporte:** Contacta al equipo de TI de USAL

## 🔒 Seguridad

- ✅ Credenciales nunca se exponen en el frontend
- ✅ Tokens se guardan en sessionStorage (no persistentes)
- ✅ Backend usa HTTPS en producción
- ✅ OAuth 2.0 estándar de la industria
- ⚠️ Usa HTTPS obligatoriamente en producción
- ⚠️ Cambia SECRET_KEY en producción
- ⚠️ No subas .env a Git (ya está en .gitignore)

## 📄 Licencia

Este proyecto es de uso interno para la Universidad del Salvador.

## 🤝 Contribuir

Si encuentras bugs o tienes sugerencias:
1. Documenta el problema claramente
2. Incluye pasos para reproducirlo
3. Contacta al equipo de desarrollo

## 📞 Soporte

**Equipo de Desarrollo TI - USAL**
- Email: soporte.ti@usal.edu.ar
- Tel: [Tu teléfono]

---

**Versión:** 1.0.0  
**Última actualización:** Octubre 2025  
**Desarrollado para:** Universidad del Salvador
