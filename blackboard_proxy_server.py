"""
Backend Proxy para Blackboard Learn API
========================================

Este servidor Flask actúa como proxy seguro entre tu frontend y Blackboard Learn.
Maneja la autenticación OAuth 2.0 sin exponer credenciales en el cliente.

Instalación:
    pip install flask flask-cors requests python-dotenv

Uso:
    python blackboard_proxy_server.py
"""

from flask import Flask, request, jsonify, redirect, session
from flask_cors import CORS
import requests
import base64
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'tu-clave-secreta-aqui-cambiar-en-produccion')
CORS(app, supports_credentials=True)

# Configuración de Blackboard
BLACKBOARD_URL = os.getenv('BLACKBOARD_URL', 'https://virtual.usal.edu.ar')
CLIENT_ID = os.getenv('BB_CLIENT_ID', 'tu-application-id')
CLIENT_SECRET = os.getenv('BB_CLIENT_SECRET', 'tu-secret')
REDIRECT_URI = os.getenv('REDIRECT_URI', 'http://localhost:5000/callback')

# Cache de tokens (en producción usar Redis o base de datos)
token_cache = {}


def get_basic_auth():
    """Genera el header de autenticación básica"""
    credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
    encoded = base64.b64encode(credentials.encode()).decode()
    return f"Basic {encoded}"


@app.route('/api/auth/login', methods=['POST'])
def initiate_oauth():
    """Inicia el flujo OAuth 2.0"""
    auth_url = (
        f"{BLACKBOARD_URL}/learn/api/public/v1/oauth2/authorizationcode"
        f"?redirect_uri={REDIRECT_URI}"
        f"&response_type=code"
        f"&client_id={CLIENT_ID}"
        f"&scope=read write delete"
    )
    
    return jsonify({
        'success': True,
        'auth_url': auth_url
    })


@app.route('/callback')
def oauth_callback():
    """Maneja el callback de OAuth y obtiene tokens"""
    code = request.args.get('code')
    
    if not code:
        return jsonify({'success': False, 'error': 'No authorization code'}), 400
    
    # Intercambiar código por token
    token_url = f"{BLACKBOARD_URL}/learn/api/public/v1/oauth2/token"
    
    data = {
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': REDIRECT_URI
    }
    
    headers = {
        'Authorization': get_basic_auth(),
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    
    try:
        response = requests.post(token_url, data=data, headers=headers)
        response.raise_for_status()
        
        tokens = response.json()
        
        # Guardar tokens en sesión
        session_id = os.urandom(16).hex()
        token_cache[session_id] = {
            'access_token': tokens['access_token'],
            'refresh_token': tokens.get('refresh_token'),
            'expires_at': datetime.now() + timedelta(seconds=tokens['expires_in'])
        }
        
        # Redirigir al frontend con el session_id
        frontend_url = os.getenv('FRONTEND_URL', 'http://localhost:8000')
        return redirect(f"{frontend_url}/dashboard.html?session={session_id}")
        
    except requests.exceptions.RequestException as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/auth/refresh', methods=['POST'])
def refresh_token():
    """Refresca un token de acceso expirado"""
    data = request.json
    session_id = data.get('session_id')
    
    if not session_id or session_id not in token_cache:
        return jsonify({'success': False, 'error': 'Invalid session'}), 401
    
    refresh_token = token_cache[session_id].get('refresh_token')
    
    if not refresh_token:
        return jsonify({'success': False, 'error': 'No refresh token'}), 401
    
    token_url = f"{BLACKBOARD_URL}/learn/api/public/v1/oauth2/token"
    
    token_data = {
        'grant_type': 'refresh_token',
        'refresh_token': refresh_token
    }
    
    headers = {
        'Authorization': get_basic_auth(),
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    
    try:
        response = requests.post(token_url, data=token_data, headers=headers)
        response.raise_for_status()
        
        tokens = response.json()
        
        # Actualizar tokens
        token_cache[session_id] = {
            'access_token': tokens['access_token'],
            'refresh_token': tokens.get('refresh_token', refresh_token),
            'expires_at': datetime.now() + timedelta(seconds=tokens['expires_in'])
        }
        
        return jsonify({
            'success': True,
            'access_token': tokens['access_token']
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'success': False, 'error': str(e)}), 500


def get_access_token(session_id):
    """Obtiene el token de acceso, refrescándolo si es necesario"""
    if session_id not in token_cache:
        return None
    
    token_info = token_cache[session_id]
    
    # Verificar si el token ha expirado
    if datetime.now() >= token_info['expires_at']:
        # Intentar refrescar
        refresh_result = refresh_token()
        if not refresh_result[0].get('success'):
            return None
        return refresh_result[0]['access_token']
    
    return token_info['access_token']


@app.route('/api/courses', methods=['GET'])
def get_courses():
    """Obtiene los cursos donde el usuario es instructor"""
    session_id = request.headers.get('X-Session-ID')
    
    access_token = get_access_token(session_id)
    if not access_token:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    
    headers = {
        'Authorization': f"Bearer {access_token}",
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.get(
            f"{BLACKBOARD_URL}/learn/api/public/v1/courses",
            headers=headers,
            params={'role': 'Instructor'}
        )
        response.raise_for_status()
        
        return jsonify({
            'success': True,
            'data': response.json()
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/courses/<course_id>/members', methods=['GET'])
def get_course_members(course_id):
    """Obtiene los miembros de un curso"""
    session_id = request.headers.get('X-Session-ID')
    
    access_token = get_access_token(session_id)
    if not access_token:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    
    headers = {
        'Authorization': f"Bearer {access_token}",
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.get(
            f"{BLACKBOARD_URL}/learn/api/public/v1/courses/{course_id}/users",
            headers=headers
        )
        response.raise_for_status()
        
        return jsonify({
            'success': True,
            'data': response.json()
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Sube un archivo a Blackboard"""
    session_id = request.headers.get('X-Session-ID')
    
    access_token = get_access_token(session_id)
    if not access_token:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    
    if 'file' not in request.files:
        return jsonify({'success': False, 'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    headers = {
        'Authorization': f"Bearer {access_token}"
    }
    
    files = {
        'file': (file.filename, file.stream, file.content_type)
    }
    
    try:
        response = requests.post(
            f"{BLACKBOARD_URL}/learn/api/public/v1/uploads",
            headers=headers,
            files=files
        )
        response.raise_for_status()
        
        return jsonify({
            'success': True,
            'data': response.json()
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/courses/<course_id>/qti/imports', methods=['POST'])
def import_qti(course_id):
    """Importa un paquete QTI (quiz) a un curso"""
    session_id = request.headers.get('X-Session-ID')
    
    access_token = get_access_token(session_id)
    if not access_token:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    
    data = request.json
    
    headers = {
        'Authorization': f"Bearer {access_token}",
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.post(
            f"{BLACKBOARD_URL}/learn/api/public/v1/courses/{course_id}/qti/imports",
            headers=headers,
            json=data
        )
        response.raise_for_status()
        
        return jsonify({
            'success': True,
            'data': response.json()
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/courses/<course_id>/contents/createAssessment', methods=['POST'])
def create_assessment(course_id):
    """Crea una evaluación en un curso"""
    session_id = request.headers.get('X-Session-ID')
    
    access_token = get_access_token(session_id)
    if not access_token:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    
    data = request.json
    
    headers = {
        'Authorization': f"Bearer {access_token}",
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.post(
            f"{BLACKBOARD_URL}/learn/api/public/v1/courses/{course_id}/contents/createAssessment",
            headers=headers,
            json=data
        )
        response.raise_for_status()
        
        return jsonify({
            'success': True,
            'data': response.json()
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Endpoint de salud del servidor"""
    return jsonify({
        'status': 'healthy',
        'blackboard_url': BLACKBOARD_URL,
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/proxy', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
def generic_proxy():
    """Proxy genérico para cualquier endpoint de Blackboard"""
    session_id = request.headers.get('X-Session-ID')
    endpoint = request.args.get('endpoint')
    
    if not endpoint:
        return jsonify({'success': False, 'error': 'No endpoint specified'}), 400
    
    access_token = get_access_token(session_id)
    if not access_token:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 401
    
    headers = {
        'Authorization': f"Bearer {access_token}",
        'Content-Type': 'application/json'
    }
    
    url = f"{BLACKBOARD_URL}{endpoint}"
    
    try:
        if request.method == 'GET':
            response = requests.get(url, headers=headers, params=request.args)
        elif request.method == 'POST':
            response = requests.post(url, headers=headers, json=request.json)
        elif request.method == 'PUT':
            response = requests.put(url, headers=headers, json=request.json)
        elif request.method == 'DELETE':
            response = requests.delete(url, headers=headers)
        elif request.method == 'PATCH':
            response = requests.patch(url, headers=headers, json=request.json)
        
        response.raise_for_status()
        
        return jsonify({
            'success': True,
            'data': response.json() if response.content else None
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    print("=" * 60)
    print("Blackboard Learn Proxy Server")
    print("=" * 60)
    print(f"Blackboard URL: {BLACKBOARD_URL}")
    print(f"Client ID: {CLIENT_ID}")
    print(f"Redirect URI: {REDIRECT_URI}")
    print("=" * 60)
    print("\nServidor iniciado en http://localhost:5000")
    print("Endpoints disponibles:")
    print("  - POST /api/auth/login")
    print("  - GET  /callback")
    print("  - POST /api/auth/refresh")
    print("  - GET  /api/courses")
    print("  - GET  /api/courses/<id>/members")
    print("  - POST /api/upload")
    print("  - POST /api/courses/<id>/qti/imports")
    print("  - POST /api/courses/<id>/contents/createAssessment")
    print("  - GET  /api/health")
    print("  - *    /api/proxy?endpoint=...")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
