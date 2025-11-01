# Guía de Integración: Dashboard Blackboard Learn REST API

## 📋 Resumen

Este documento explica cómo integrar completamente el Dashboard con la API REST de Blackboard Learn para gestionar cuestionarios de forma automática.

## 🔑 Configuración Inicial

### 1. Registro en el Developer Portal de Blackboard

Para usar la API REST de Blackboard necesitas:

1. **Crear una cuenta de desarrollador:**
   - Ve a: https://developer.blackboard.com/portal/
   - Registra una cuenta gratuita
   - Completa tu perfil

2. **Registrar tu aplicación:**
   - En el portal, ve a "My Applications"
   - Click en "Register a new application"
   - Completa los datos:
     - **Application Name:** Dashboard USAL Cuestionarios
     - **Description:** Generador y gestor de cuestionarios para Blackboard
     - **Domain(s):** Tu dominio o localhost para desarrollo
   
3. **Obtener credenciales:**
   Recibirás:
   - **Application ID** (Key)
   - **Secret**
   
   ⚠️ **IMPORTANTE:** Guarda estas credenciales de forma segura.

### 2. Configurar la integración en Blackboard Learn

El administrador de tu instancia de Blackboard debe:

1. Ir al **Panel del Administrador** → **Integraciones** → **REST API Integrations**
2. Click en **"Create Integration"**
3. Ingresar el **Application ID** que obtuviste
4. Seleccionar un usuario de Learn para la integración
5. Configurar:
   - **End User Access:** Yes (para que cada profesor use sus propias credenciales)
   - **Authorized to Act as User:** Yes

## 🔐 Autenticación OAuth 2.0

Blackboard Learn usa OAuth 2.0 para autenticar aplicaciones REST.

### Flujo de Autenticación de Tres Pasos (3-Legged OAuth)

```javascript
// 1. Obtener código de autorización
async function initiateOAuth() {
    const baseUrl = 'https://virtual.usal.edu.ar';
    const clientId = 'TU_APPLICATION_ID';
    const redirectUri = 'https://tu-dominio.com/callback';
    
    const authUrl = `${baseUrl}/learn/api/public/v1/oauth2/authorizationcode` +
        `?redirect_uri=${encodeURIComponent(redirectUri)}` +
        `&response_type=code` +
        `&client_id=${clientId}` +
        `&scope=read write delete`;
    
    // Redirigir al usuario
    window.location.href = authUrl;
}

// 2. Intercambiar código por token
async function exchangeCodeForToken(authCode) {
    const baseUrl = 'https://virtual.usal.edu.ar';
    const clientId = 'TU_APPLICATION_ID';
    const clientSecret = 'TU_SECRET';
    
    const response = await fetch(`${baseUrl}/learn/api/public/v1/oauth2/token`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded'
        },
        body: new URLSearchParams({
            'grant_type': 'authorization_code',
            'code': authCode,
            'redirect_uri': 'https://tu-dominio.com/callback'
        }),
        headers: {
            'Authorization': 'Basic ' + btoa(clientId + ':' + clientSecret)
        }
    });
    
    const data = await response.json();
    return {
        accessToken: data.access_token,
        refreshToken: data.refresh_token,
        expiresIn: data.expires_in
    };
}

// 3. Usar el token en llamadas API
async function makeApiCall(endpoint, accessToken) {
    const baseUrl = 'https://virtual.usal.edu.ar';
    
    const response = await fetch(`${baseUrl}${endpoint}`, {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${accessToken}`,
            'Content-Type': 'application/json'
        }
    });
    
    return await response.json();
}
```

## 📚 Endpoints Principales de la API

### 1. Obtener Cursos del Profesor

```javascript
// GET /learn/api/public/v1/courses
async function getMyCourses(accessToken) {
    const response = await fetch(
        'https://virtual.usal.edu.ar/learn/api/public/v1/courses?role=Instructor',
        {
            headers: {
                'Authorization': `Bearer ${accessToken}`,
                'Content-Type': 'application/json'
            }
        }
    );
    
    const data = await response.json();
    return data.results;
}
```

**Respuesta esperada:**
```json
{
  "results": [
    {
      "id": "_12345_1",
      "courseId": "MATH101",
      "name": "Matemática I",
      "description": "Curso de matemática básica",
      "created": "2024-01-15T10:00:00.000Z",
      "organization": false,
      "ultraStatus": "Ultra",
      "allowGuests": false,
      "enrollment": {
        "type": "InstructorLed"
      }
    }
  ]
}
```

### 2. Subir Archivo (necesario antes de crear contenido)

```javascript
// POST /learn/api/public/v1/uploads
async function uploadFile(file, accessToken) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch(
        'https://virtual.usal.edu.ar/learn/api/public/v1/uploads',
        {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${accessToken}`
            },
            body: formData
        }
    );
    
    const data = await response.json();
    return data.id; // ID del archivo subido
}
```

### 3. Importar Pool de Preguntas

Para importar un archivo ZIP con preguntas:

```javascript
// POST /learn/api/public/v1/courses/{courseId}/qti/imports
async function importQuizPool(courseId, zipFileId, accessToken) {
    const response = await fetch(
        `https://virtual.usal.edu.ar/learn/api/public/v1/courses/${courseId}/qti/imports`,
        {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${accessToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                uploadId: zipFileId,
                assessmentType: 'Pool'
            })
        }
    );
    
    return await response.json();
}
```

### 4. Crear Assessment (Evaluación)

```javascript
// POST /learn/api/public/v1/courses/{courseId}/contents/createAssessment
async function createAssessment(courseId, assessmentData, accessToken) {
    const response = await fetch(
        `https://virtual.usal.edu.ar/learn/api/public/v1/courses/${courseId}/contents/createAssessment`,
        {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${accessToken}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                title: assessmentData.title,
                description: assessmentData.description,
                position: 0,
                availability: {
                    available: "Yes"
                },
                score: {
                    possible: assessmentData.points
                }
            })
        }
    );
    
    return await response.json();
}
```

### 5. Obtener Membresías del Curso

```javascript
// GET /learn/api/public/v1/courses/{courseId}/users
async function getCourseMembers(courseId, accessToken) {
    const response = await fetch(
        `https://virtual.usal.edu.ar/learn/api/public/v1/courses/${courseId}/users`,
        {
            headers: {
                'Authorization': `Bearer ${accessToken}`,
                'Content-Type': 'application/json'
            }
        }
    );
    
    return await response.json();
}
```

## 🔄 Flujo Completo de Importación

```javascript
async function importQuizToBlackboard(courseId, quizZipBlob, accessToken) {
    try {
        // 1. Subir el archivo ZIP
        console.log('Subiendo archivo ZIP...');
        const uploadId = await uploadFile(quizZipBlob, accessToken);
        
        // 2. Importar como pool de preguntas
        console.log('Importando pool de preguntas...');
        const importResult = await importQuizPool(courseId, uploadId, accessToken);
        
        // 3. Opcional: Crear una evaluación usando el pool
        console.log('Creando evaluación...');
        const assessment = await createAssessment(courseId, {
            title: 'Cuestionario Generado con IA',
            description: 'Preguntas generadas automáticamente',
            points: 100
        }, accessToken);
        
        return {
            success: true,
            poolId: importResult.id,
            assessmentId: assessment.id
        };
        
    } catch (error) {
        console.error('Error en importación:', error);
        return {
            success: false,
            error: error.message
        };
    }
}
```

## 🛠️ Implementación en el Dashboard

### Actualizar función de conexión

```javascript
async function connectToBlackboard() {
    const url = document.getElementById('bbUrl').value;
    
    // Iniciar OAuth
    const clientId = 'TU_APPLICATION_ID'; // Configura esto
    const redirectUri = window.location.origin + '/callback.html';
    
    const authUrl = `${url}/learn/api/public/v1/oauth2/authorizationcode` +
        `?redirect_uri=${encodeURIComponent(redirectUri)}` +
        `&response_type=code` +
        `&client_id=${clientId}` +
        `&scope=read write`;
    
    // Abrir ventana de autorización
    const authWindow = window.open(
        authUrl,
        'Blackboard Authorization',
        'width=600,height=700'
    );
    
    // Escuchar el callback
    window.addEventListener('message', async (event) => {
        if (event.data.type === 'oauth_callback') {
            const authCode = event.data.code;
            
            // Intercambiar código por token
            const tokens = await exchangeCodeForToken(authCode);
            
            // Guardar tokens
            sessionStorage.setItem('bb_access_token', tokens.accessToken);
            sessionStorage.setItem('bb_refresh_token', tokens.refreshToken);
            
            // Actualizar estado
            blackboardSession = {
                url: url,
                accessToken: tokens.accessToken,
                connected: true
            };
            
            updateConnectionStatus(true);
            authWindow.close();
        }
    });
}
```

### Actualizar función de carga de cursos

```javascript
async function loadMyCourses() {
    if (!blackboardSession || !blackboardSession.accessToken) {
        showAlert('coursesAlert', 'Por favor conéctate a Blackboard primero', 'danger');
        return;
    }

    document.getElementById('coursesLoading').classList.add('show');
    
    try {
        const accessToken = blackboardSession.accessToken;
        const baseUrl = blackboardSession.url;
        
        // Llamada real a la API
        const response = await fetch(
            `${baseUrl}/learn/api/public/v1/courses?role=Instructor`,
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        );
        
        if (!response.ok) {
            throw new Error('Error al cargar cursos');
        }
        
        const data = await response.json();
        myCourses = data.results;
        
        displayCourses();
        showAlert('coursesAlert', `✅ Se cargaron ${myCourses.length} cursos`, 'success');
        
    } catch (error) {
        console.error('Error:', error);
        showAlert('coursesAlert', '❌ Error al cargar cursos: ' + error.message, 'danger');
    } finally {
        document.getElementById('coursesLoading').classList.remove('show');
    }
}
```

### Actualizar función de importación

```javascript
async function importQuizToCourses() {
    const checkboxes = document.querySelectorAll('#courseSelector input[type="checkbox"]:checked');
    
    if (checkboxes.length === 0) {
        alert('Por favor selecciona al menos un curso');
        return;
    }

    const selectedCourseIds = Array.from(checkboxes).map(cb => cb.value);
    const accessToken = blackboardSession.accessToken;
    
    showAlert('generatorAlert', `Importando cuestionario...`, 'info');
    
    try {
        // 1. Generar el ZIP del cuestionario
        const quizZipBlob = await generateQuizZipBlob();
        
        // 2. Importar a cada curso seleccionado
        const results = [];
        for (const courseId of selectedCourseIds) {
            const result = await importQuizToBlackboard(courseId, quizZipBlob, accessToken);
            results.push(result);
        }
        
        const successful = results.filter(r => r.success).length;
        showAlert('generatorAlert', 
            `✅ Cuestionario importado exitosamente a ${successful} curso(s)`, 
            'success'
        );
        hideImportPanel();
        
    } catch (error) {
        console.error('Error:', error);
        showAlert('generatorAlert', '❌ Error al importar: ' + error.message, 'danger');
    }
}

async function generateQuizZipBlob() {
    const questions = parseQuestions(currentQuiz);
    const resXML = generateResXML(questions);
    const manifestXML = generateManifestXML();

    const zip = new JSZip();
    zip.file('res00001.dat', resXML);
    zip.file('imsmanifest.xml', manifestXML);

    return await zip.generateAsync({ type: 'blob' });
}
```

## 📝 Archivo callback.html

Crea un archivo `callback.html` para manejar el retorno de OAuth:

```html
<!DOCTYPE html>
<html>
<head>
    <title>Blackboard Authorization</title>
</head>
<body>
    <h2>Autorizando...</h2>
    <p>Cerrando ventana...</p>
    
    <script>
        // Obtener el código de autorización de la URL
        const urlParams = new URLSearchParams(window.location.search);
        const code = urlParams.get('code');
        
        if (code) {
            // Enviar el código a la ventana padre
            window.opener.postMessage({
                type: 'oauth_callback',
                code: code
            }, '*');
            
            // Cerrar esta ventana
            window.close();
        } else {
            alert('Error en la autorización');
        }
    </script>
</body>
</html>
```

## 🔒 Consideraciones de Seguridad

1. **Nunca expongas el Client Secret en el frontend**
   - Usa un backend proxy para intercambiar códigos por tokens
   - El Secret debe estar en el servidor

2. **Tokens de acceso**
   - Los tokens expiran (típicamente en 1 hora)
   - Implementa refresh de tokens automático
   - Guarda tokens en sessionStorage, no localStorage

3. **CORS**
   - Blackboard debe tener tu dominio en la whitelist
   - Contacta al administrador de Blackboard para configurarlo

4. **HTTPS obligatorio**
   - OAuth 2.0 requiere HTTPS en producción
   - Usa localhost para desarrollo

## 🐛 Debugging

### Activar logs detallados

```javascript
// Agrega esto al inicio de tu script
const DEBUG = true;

function logApi(method, url, data, response) {
    if (DEBUG) {
        console.group(`API Call: ${method} ${url}`);
        console.log('Request:', data);
        console.log('Response:', response);
        console.groupEnd();
    }
}
```

### Errores comunes

1. **401 Unauthorized**
   - Token expirado → Usa refresh token
   - Token inválido → Re-autenticar

2. **403 Forbidden**
   - Permisos insuficientes → Verificar roles
   - Aplicación no autorizada → Verificar en admin panel

3. **404 Not Found**
   - Endpoint incorrecto → Verificar versión API
   - Recurso no existe → Verificar IDs

4. **CORS Error**
   - Dominio no autorizado → Contactar admin
   - Usar proxy server como solución temporal

## 📚 Recursos Adicionales

- **Documentación oficial:** https://docs.anthology.com/docs/blackboard/rest-apis
- **Developer Portal:** https://developer.blackboard.com
- **Swagger API Explorer:** https://developer.blackboard.com/portal/displayApi/Learn
- **Community:** https://community.blackboard.com/developers

## 🚀 Próximos Pasos

1. Registrar aplicación en Developer Portal
2. Configurar OAuth 2.0 correctamente
3. Implementar backend proxy (recomendado)
4. Probar en entorno de desarrollo
5. Desplegar en producción con HTTPS

## 💡 Mejoras Sugeridas

1. **Cache de cursos**: Guardar cursos en localStorage para carga rápida
2. **Sincronización automática**: Actualizar cursos cada X minutos
3. **Historial de importaciones**: Guardar registro de cuestionarios importados
4. **Plantillas de cuestionarios**: Guardar configuraciones frecuentes
5. **Estadísticas**: Mostrar métricas de uso de cuestionarios
6. **Validación de preguntas**: Verificar formato antes de importar
7. **Vista previa mejorada**: Renderizar preguntas como se verán en Blackboard
8. **Edición inline**: Permitir editar preguntas antes de importar

---

**¿Necesitas ayuda?** Contacta al equipo de desarrollo o consulta la documentación oficial de Blackboard.
