# 🚀 Synology Document Manager

Sistema de gestión de documentos inteligente para servidores Synology, inspirado en [Papermerge DMS](https://www.papermerge.com/).

## ✨ Características Principales

### 🔍 **Reconocimiento Automático (OCR)**
- Extracción automática de texto de imágenes y PDFs
- Reconocimiento de fechas en documentos
- Clasificación automática por tipo de documento

### 📁 **Organización Inteligente**
- Clasificación automática por categorías (Luz, Agua, Gas, etc.)
- Organización por año y mes
- Estructura de directorios automática en `/volume2`

### 🎯 **Tipos de Documentos Soportados**
- **Servicios Públicos**: Luz, Agua, Gas
- **Telecomunicaciones**: Teléfono, Internet, Fibra
- **Financieros**: Bancos, Seguros, Impuestos
- **Personales**: DNI, Pasaportes, Certificados
- **Otros**: Categoría general para documentos no clasificados

### 🌐 **Interfaz Web Moderna**
- Diseño responsive inspirado en Papermerge DMS
- Drag & Drop para subida de archivos
- Filtros avanzados por fecha, tipo y categoría
- Búsqueda en tiempo real

## 🛠️ Instalación en Synology

### 1. **Requisitos Previos**
```bash
# Instalar Python 3.8+ en Synology
# Instalar Tesseract OCR
sudo synopkg install tesseract
```

### 2. **Clonar el Proyecto**
```bash
cd /volume2
git clone <tu-repositorio> documentos_synology
cd documentos_synology
```

### 3. **Instalar Dependencias**
```bash
pip3 install -r requirements.txt
```

### 4. **Configurar Tesseract**
```bash
# Instalar idioma español
sudo apt-get install tesseract-ocr-spa
```

### 5. **Ejecutar la Aplicación**
```bash
python3 app.py
```

## 📁 Estructura de Directorios

```
/volume2/documentos_synology/
├── 2024/
│   ├── 01/
│   │   ├── Luz/
│   │   ├── Agua/
│   │   ├── Gas/
│   │   └── Documentos Personales/
│   ├── 02/
│   └── ...
├── 2023/
└── ...
```

## 🔧 Configuración

### Variables de Entorno
```bash
# En app.py
SYNOLOGY_VOLUME = "/volume2"  # Volumen de Synology
UPLOAD_FOLDER = "/volume2/documentos_synology"  # Carpeta de documentos
```

### Puerto y IP
```bash
# La aplicación se ejecuta en:
http://192.168.1.170:5000
```

## 📱 Uso de la Aplicación

### 1. **Subir Documentos**
- Arrastra y suelta archivos en la zona de upload
- O haz clic en "Seleccionar Archivos"
- Formatos soportados: PDF, PNG, JPG, JPEG, TIFF, BMP

### 2. **Clasificación Automática**
- La aplicación detecta automáticamente el tipo de documento
- Extrae fechas del contenido o nombre del archivo
- Organiza en carpetas por año/mes/tipo

### 3. **Gestión de Documentos**
- Ver estadísticas en tiempo real
- Filtrar por año, mes y tipo
- Buscar documentos por texto
- Descargar o eliminar archivos

## 🎨 Características del Diseño

### **Inspirado en Papermerge DMS**
- Interfaz limpia y profesional
- Sidebar con categorías y herramientas
- Cards modernos para documentos
- Paleta de colores profesional
- Iconografía FontAwesome

### **Responsive Design**
- Adaptable a dispositivos móviles
- Grid system flexible
- Navegación intuitiva

## 🔒 Seguridad

- Validación de tipos de archivo
- Sanitización de nombres de archivo
- Límite de tamaño de archivo (16MB)
- Acceso restringido por IP local

## 📊 API Endpoints

### **Subir Documentos**
```
POST /upload
Content-Type: multipart/form-data
```

### **Listar Documentos**
```
GET /documents
```

### **Estadísticas**
```
GET /stats
```

### **Descargar Documento**
```
GET /download/<path>
```

### **Eliminar Documento**
```
DELETE /delete/<path>
```

## 🚀 Despliegue en Producción

### **Usando Gunicorn**
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### **Configuración de Synology**
- Crear tarea programada para ejecutar la aplicación
- Configurar firewall para permitir puerto 5000
- Establecer permisos de carpeta adecuados

## 🐛 Solución de Problemas

### **Error de Tesseract**
```bash
# Verificar instalación
tesseract --version

# Instalar idioma español
sudo apt-get install tesseract-ocr-spa
```

### **Permisos de Carpeta**
```bash
# Establecer permisos en Synology
chmod -R 755 /volume2/documentos_synology
chown -R admin:users /volume2/documentos_synology
```

### **Puerto en Uso**
```bash
# Verificar puerto
netstat -tulpn | grep :5000

# Cambiar puerto en app.py si es necesario
app.run(host='0.0.0.0', port=5001, debug=False)
```

## 📈 Mejoras Futuras

- [ ] Soporte para múltiples usuarios
- [ ] Sistema de etiquetas personalizadas
- [ ] Búsqueda avanzada por contenido
- [ ] Exportación de metadatos
- [ ] Integración con servicios en la nube
- [ ] API REST completa
- [ ] Sistema de notificaciones
- [ ] Backup automático

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 🙏 Agradecimientos

- Inspirado en [Papermerge DMS](https://www.papermerge.com/)
- Iconos de [FontAwesome](https://fontawesome.com/)
- Framework web [Flask](https://flask.palletsprojects.com/)
- OCR con [Tesseract](https://github.com/tesseract-ocr/tesseract)

---

**Desarrollado para servidores Synology NAS** 🖥️📁

