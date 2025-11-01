#!/bin/bash

# Script de Instalación Rápida - Dashboard Blackboard USAL
# =========================================================

echo "╔══════════════════════════════════════════════════════════╗"
echo "║   Dashboard Blackboard Learn - Instalación Rápida       ║"
echo "║   Universidad del Salvador                               ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Función para imprimir mensajes
print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${YELLOW}ℹ${NC} $1"
}

# Verificar Python
echo "Verificando requisitos..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 no está instalado"
    echo "Por favor instala Python 3.9 o superior"
    exit 1
fi
print_success "Python encontrado: $(python3 --version)"

# Verificar pip
if ! command -v pip3 &> /dev/null; then
    print_error "pip3 no está instalado"
    echo "Por favor instala pip3"
    exit 1
fi
print_success "pip3 encontrado"

echo ""
echo "¿Qué deseas instalar?"
echo "1) Solo Frontend (desarrollo/prueba local)"
echo "2) Frontend + Backend (producción recomendada)"
echo "3) Salir"
read -p "Selecciona una opción (1-3): " option

case $option in
    1)
        echo ""
        print_info "Instalando solo Frontend..."
        
        # Verificar si existe el archivo
        if [ ! -f "blackboard_dashboard.html" ]; then
            print_error "No se encuentra blackboard_dashboard.html"
            exit 1
        fi
        
        # Iniciar servidor HTTP simple
        echo ""
        print_success "Instalación completa!"
        echo ""
        echo "Para iniciar el dashboard:"
        echo "  python3 -m http.server 8000"
        echo ""
        echo "Luego abre en tu navegador:"
        echo "  http://localhost:8000/blackboard_dashboard.html"
        echo ""
        
        read -p "¿Iniciar servidor ahora? (s/n): " start_server
        if [ "$start_server" = "s" ] || [ "$start_server" = "S" ]; then
            print_info "Iniciando servidor en puerto 8000..."
            python3 -m http.server 8000
        fi
        ;;
        
    2)
        echo ""
        print_info "Instalando Frontend + Backend..."
        
        # Crear entorno virtual
        echo ""
        print_info "Creando entorno virtual..."
        python3 -m venv venv
        
        # Activar entorno virtual
        source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null
        
        if [ $? -eq 0 ]; then
            print_success "Entorno virtual creado y activado"
        else
            print_error "Error al activar entorno virtual"
            exit 1
        fi
        
        # Instalar dependencias
        echo ""
        print_info "Instalando dependencias de Python..."
        pip install -r requirements.txt
        
        if [ $? -eq 0 ]; then
            print_success "Dependencias instaladas"
        else
            print_error "Error al instalar dependencias"
            exit 1
        fi
        
        # Configurar .env
        echo ""
        print_info "Configurando archivo .env..."
        if [ ! -f ".env" ]; then
            cp .env.example .env
            print_success "Archivo .env creado desde .env.example"
            echo ""
            print_info "⚠️  IMPORTANTE: Edita el archivo .env con tus credenciales"
            echo ""
            read -p "¿Quieres editar el archivo .env ahora? (s/n): " edit_env
            if [ "$edit_env" = "s" ] || [ "$edit_env" = "S" ]; then
                ${EDITOR:-nano} .env
            fi
        else
            print_info "Archivo .env ya existe"
        fi
        
        # Instrucciones finales
        echo ""
        print_success "¡Instalación completa!"
        echo ""
        echo "═══════════════════════════════════════════════════════"
        echo "Próximos pasos:"
        echo "═══════════════════════════════════════════════════════"
        echo ""
        echo "1. Asegúrate de haber editado el archivo .env con:"
        echo "   - BB_CLIENT_ID (de developer.blackboard.com)"
        echo "   - BB_CLIENT_SECRET"
        echo "   - BLACKBOARD_URL"
        echo ""
        echo "2. Iniciar el backend:"
        echo "   source venv/bin/activate  # En Windows: venv\\Scripts\\activate"
        echo "   python blackboard_proxy_server.py"
        echo ""
        echo "3. En otra terminal, iniciar el frontend:"
        echo "   python3 -m http.server 8000"
        echo ""
        echo "4. Abrir en navegador:"
        echo "   http://localhost:8000/blackboard_dashboard.html"
        echo ""
        echo "═══════════════════════════════════════════════════════"
        
        read -p "¿Iniciar servidores ahora? (s/n): " start_servers
        if [ "$start_servers" = "s" ] || [ "$start_servers" = "S" ]; then
            # Iniciar backend en background
            print_info "Iniciando backend en puerto 5000..."
            python blackboard_proxy_server.py &
            BACKEND_PID=$!
            sleep 2
            
            # Iniciar frontend
            print_info "Iniciando frontend en puerto 8000..."
            echo ""
            echo "Backend corriendo en: http://localhost:5000"
            echo "Frontend disponible en: http://localhost:8000/blackboard_dashboard.html"
            echo ""
            echo "Presiona Ctrl+C para detener ambos servidores"
            
            # Trap para limpiar al salir
            trap "kill $BACKEND_PID 2>/dev/null" EXIT
            
            python3 -m http.server 8000
        fi
        ;;
        
    3)
        echo "Instalación cancelada"
        exit 0
        ;;
        
    *)
        print_error "Opción inválida"
        exit 1
        ;;
esac
