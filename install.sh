#!/bin/bash

# 🚀 Script de Instalación para Synology Document Manager
# Basado en Papermerge DMS

echo "🚀 Instalando Synology Document Manager..."
echo "=========================================="

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Verificar si estamos en Synology
if [[ ! -d "/volume2" ]]; then
    echo -e "${RED}❌ Error: No se detectó un servidor Synology (no existe /volume2)${NC}"
    echo "Este script está diseñado para ejecutarse en servidores Synology NAS"
    exit 1
fi

# Verificar Python
echo -e "${BLUE}🔍 Verificando Python...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 no está instalado${NC}"
    echo "Por favor instala Python 3.8+ desde el Centro de Paquetes de Synology"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✅ Python $PYTHON_VERSION detectado${NC}"

# Verificar pip
echo -e "${BLUE}🔍 Verificando pip...${NC}"
if ! command -v pip3 &> /dev/null; then
    echo -e "${YELLOW}⚠️  pip3 no está instalado, instalando...${NC}"
    python3 -m ensurepip --upgrade
fi

echo -e "${GREEN}✅ pip3 disponible${NC}"

# Verificar Tesseract
echo -e "${BLUE}🔍 Verificando Tesseract OCR...${NC}"
if ! command -v tesseract &> /dev/null; then
    echo -e "${YELLOW}⚠️  Tesseract no está instalado${NC}"
    echo "Instalando Tesseract desde el Centro de Paquetes de Synology..."
    echo "Por favor instala 'Tesseract OCR' desde el Centro de Paquetes y ejecuta este script nuevamente"
    exit 1
fi

TESSERACT_VERSION=$(tesseract --version | head -n1 | cut -d' ' -f2)
echo -e "${GREEN}✅ Tesseract $TESSERACT_VERSION detectado${NC}"

# Crear directorio de la aplicación
APP_DIR="/volume2/documentos_synology"
echo -e "${BLUE}📁 Creando directorio de la aplicación en $APP_DIR...${NC}"

if [[ -d "$APP_DIR" ]]; then
    echo -e "${YELLOW}⚠️  El directorio ya existe, haciendo backup...${NC}"
    mv "$APP_DIR" "${APP_DIR}_backup_$(date +%Y%m%d_%H%M%S)"
fi

mkdir -p "$APP_DIR"
cd "$APP_DIR"

# Crear entorno virtual
echo -e "${BLUE}🐍 Creando entorno virtual de Python...${NC}"
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
echo -e "${BLUE}📦 Instalando dependencias de Python...${NC}"
pip install --upgrade pip
pip install -r requirements.txt

# Verificar instalación de dependencias
echo -e "${BLUE}🔍 Verificando instalación...${NC}"
python3 -c "import flask, PIL, pytesseract, dateutil" 2>/dev/null
if [[ $? -eq 0 ]]; then
    echo -e "${GREEN}✅ Todas las dependencias instaladas correctamente${NC}"
else
    echo -e "${RED}❌ Error al instalar dependencias${NC}"
    exit 1
fi

# Crear directorios necesarios
echo -e "${BLUE}📁 Creando estructura de directorios...${NC}"
mkdir -p logs
mkdir -p temp
mkdir -p backups

# Configurar permisos
echo -e "${BLUE}🔐 Configurando permisos...${NC}"
chmod -R 755 "$APP_DIR"
chown -R admin:users "$APP_DIR"

# Crear archivo de configuración
echo -e "${BLUE}⚙️  Creando archivo de configuración...${NC}"
cat > config.py << EOF
# Configuración de Synology Document Manager
import os

# Configuración del servidor
HOST = '0.0.0.0'
PORT = 5000
DEBUG = False

# Configuración de Synology
SYNOLOGY_VOLUME = "/volume2"
UPLOAD_FOLDER = os.path.join(SYNOLOGY_VOLUME, "documentos_synology")

# Configuración de archivos
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'tiff', 'bmp'}

# Configuración de OCR
TESSERACT_LANG = 'spa'  # Español
TESSERACT_CONFIG = '--psm 6'  # Modo de segmentación

# Configuración de logging
LOG_LEVEL = 'INFO'
LOG_FILE = os.path.join(SYNOLOGY_VOLUME, "documentos_synology/logs/app.log")

# Configuración de seguridad
SECRET_KEY = '$(openssl rand -hex 32)'
EOF

# Crear script de inicio
echo -e "${BLUE}🚀 Creando script de inicio...${NC}"
cat > start.sh << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
export FLASK_APP=app.py
export FLASK_ENV=production
python3 app.py
EOF

chmod +x start.sh

# Crear script de parada
echo -e "${BLUE}🛑 Creando script de parada...${NC}"
cat > stop.sh << 'EOF'
#!/bin/bash
pkill -f "python3 app.py"
echo "Aplicación detenida"
EOF

chmod +x stop.sh

# Crear servicio systemd (opcional)
echo -e "${BLUE}🔧 Creando servicio systemd...${NC}"
cat > synology-document-manager.service << EOF
[Unit]
Description=Synology Document Manager
After=network.target

[Service]
Type=simple
User=admin
WorkingDirectory=$APP_DIR
ExecStart=$APP_DIR/venv/bin/python app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Crear script de mantenimiento
echo -e "${BLUE}🔧 Creando script de mantenimiento...${NC}"
cat > maintenance.sh << 'EOF'
#!/bin/bash
echo "🧹 Ejecutando mantenimiento..."

# Limpiar archivos temporales
rm -rf temp/*

# Hacer backup de la base de datos (si existe)
if [[ -f "documents.db" ]]; then
    cp documents.db "backups/documents_$(date +%Y%m%d_%H%M%S).db"
fi

# Limpiar logs antiguos (mantener solo los últimos 30 días)
find logs -name "*.log" -mtime +30 -delete

echo "✅ Mantenimiento completado"
EOF

chmod +x maintenance.sh

# Crear tarea programada en Synology
echo -e "${BLUE}📅 Configurando tarea programada...${NC}"
cat > setup_cron.sh << 'EOF'
#!/bin/bash
# Agregar tarea programada para mantenimiento diario
(crontab -l 2>/dev/null; echo "0 2 * * * $APP_DIR/maintenance.sh") | crontab -
echo "Tarea programada configurada para ejecutarse diariamente a las 2:00 AM"
EOF

chmod +x setup_cron.sh

# Crear archivo de estado
echo -e "${BLUE}📊 Creando archivo de estado...${NC}"
cat > status.txt << EOF
Synology Document Manager - Estado de Instalación
================================================
Fecha de instalación: $(date)
Directorio: $APP_DIR
Python: $PYTHON_VERSION
Tesseract: $TESSERACT_VERSION
Estado: Instalado correctamente

Para iniciar la aplicación:
cd $APP_DIR
./start.sh

Para detener la aplicación:
./stop.sh

Para ver logs:
tail -f logs/app.log

Acceso web: http://$(hostname -I | awk '{print $1}'):5000
EOF

# Probar la aplicación
echo -e "${BLUE}🧪 Probando la aplicación...${NC}"
cd "$APP_DIR"
source venv/bin/activate

# Verificar que la aplicación puede importar correctamente
python3 -c "
import app
print('✅ Aplicación importada correctamente')
print(f'📁 Volumen configurado: {app.SYNOLOGY_VOLUME}')
print(f'📂 Carpeta de documentos: {app.UPLOAD_FOLDER}')
"

if [[ $? -eq 0 ]]; then
    echo -e "${GREEN}✅ Aplicación probada correctamente${NC}"
else
    echo -e "${RED}❌ Error al probar la aplicación${NC}"
    exit 1
fi

# Mostrar información final
echo ""
echo -e "${GREEN}🎉 ¡Instalación completada exitosamente!${NC}"
echo "=========================================="
echo ""
echo -e "${BLUE}📁 Ubicación de la aplicación:${NC} $APP_DIR"
echo -e "${BLUE}🌐 URL de acceso:${NC} http://$(hostname -I | awk '{print $1}'):5000"
echo -e "${BLUE}📊 Volumen configurado:${NC} /volume2"
echo ""
echo -e "${YELLOW}📋 Comandos útiles:${NC}"
echo "  Iniciar:     cd $APP_DIR && ./start.sh"
echo "  Detener:     ./stop.sh"
echo "  Mantenimiento: ./maintenance.sh"
echo "  Ver logs:    tail -f logs/app.log"
echo ""
echo -e "${YELLOW}⚠️  Importante:${NC}"
echo "  1. Configura el firewall para permitir el puerto 5000"
echo "  2. Ejecuta ./setup_cron.sh para configurar mantenimiento automático"
echo "  3. La aplicación se ejecuta como servicio del usuario 'admin'"
echo ""
echo -e "${GREEN}🚀 ¡Tu Synology Document Manager está listo para usar!${NC}"
echo ""
echo "Para más información, consulta el archivo README.md"
echo "Inspirado en Papermerge DMS: https://www.papermerge.com/"

