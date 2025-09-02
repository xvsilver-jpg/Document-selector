#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import shutil
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from PIL import Image
import pytesseract
from dateutil import parser
import re

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Configuración para Synology
SYNOLOGY_VOLUME = "/volume2"
UPLOAD_FOLDER = os.path.join(SYNOLOGY_VOLUME, "documentos_synology")
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'tiff', 'bmp'}

# Crear directorios si no existen
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_date_from_text(text):
    """Extrae fechas del texto usando patrones comunes"""
    # Patrones de fecha comunes
    date_patterns = [
        r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',  # DD/MM/YYYY o DD-MM-YYYY
        r'\d{4}[/-]\d{1,2}[/-]\d{1,2}',    # YYYY/MM/DD o YYYY-MM-DD
        r'\d{1,2}\s+(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\s+\d{4}',  # DD Mes YYYY
        r'\d{1,2}\s+(?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic)\s+\d{4}',  # DD Mes YYYY (abreviado)
    ]
    
    for pattern in date_patterns:
        matches = re.findall(pattern, text.lower())
        if matches:
            try:
                # Intentar parsear la primera fecha encontrada
                date_str = matches[0]
                if 'enero' in date_str or 'ene' in date_str:
                    date_str = date_str.replace('enero', '01').replace('ene', '01')
                elif 'febrero' in date_str or 'feb' in date_str:
                    date_str = date_str.replace('febrero', '02').replace('feb', '02')
                elif 'marzo' in date_str or 'mar' in date_str:
                    date_str = date_str.replace('marzo', '03').replace('mar', '03')
                elif 'abril' in date_str or 'abr' in date_str:
                    date_str = date_str.replace('abril', '04').replace('abr', '04')
                elif 'mayo' in date_str or 'may' in date_str:
                    date_str = date_str.replace('mayo', '05').replace('may', '05')
                elif 'junio' in date_str or 'jun' in date_str:
                    date_str = date_str.replace('junio', '06').replace('jun', '06')
                elif 'julio' in date_str or 'jul' in date_str:
                    date_str = date_str.replace('julio', '07').replace('jul', '07')
                elif 'agosto' in date_str or 'ago' in date_str:
                    date_str = date_str.replace('agosto', '08').replace('ago', '08')
                elif 'septiembre' in date_str or 'sep' in date_str:
                    date_str = date_str.replace('septiembre', '09').replace('sep', '09')
                elif 'octubre' in date_str or 'oct' in date_str:
                    date_str = date_str.replace('octubre', '10').replace('oct', '10')
                elif 'noviembre' in date_str or 'nov' in date_str:
                    date_str = date_str.replace('noviembre', '11').replace('nov', '11')
                elif 'diciembre' in date_str or 'dic' in date_str:
                    date_str = date_str.replace('diciembre', '12').replace('dic', '12')
                
                parsed_date = parser.parse(date_str, dayfirst=True, fuzzy=True)
                return parsed_date.strftime('%Y-%m-%d')
            except:
                continue
    
    return None

def get_document_type(text):
    """Determina el tipo de documento basado en palabras clave"""
    text_lower = text.lower()
    
    if any(word in text_lower for word in ['luz', 'electricidad', 'iberdrola', 'endesa', 'naturgy']):
        return 'Luz'
    elif any(word in text_lower for word in ['agua', 'canal', 'suministro', 'consumo']):
        return 'Agua'
    elif any(word in text_lower for word in ['gas', 'natural', 'butano', 'propano']):
        return 'Gas'
    elif any(word in text_lower for word in ['telefono', 'movil', 'internet', 'fibra', 'adsl']):
        return 'Telecomunicaciones'
    elif any(word in text_lower for word in ['seguro', 'coche', 'hogar', 'vida', 'salud']):
        return 'Seguros'
    elif any(word in text_lower for word in ['banco', 'cuenta', 'tarjeta', 'hipoteca', 'prestamo']):
        return 'Bancario'
    elif any(word in text_lower for word in ['impuestos', 'hacienda', 'iva', 'irpf']):
        return 'Impuestos'
    elif any(word in text_lower for word in ['dni', 'pasaporte', 'carnet', 'certificado', 'partida']):
        return 'Documentos Personales'
    else:
        return 'Otros'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No se seleccionó ningún archivo'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No se seleccionó ningún archivo'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        
        # Extraer fecha del nombre del archivo si es posible
        date_from_filename = extract_date_from_text(filename)
        
        # Guardar archivo temporalmente
        temp_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(temp_path)
        
        # Intentar extraer texto si es una imagen
        extracted_text = ""
        document_type = "Otros"
        
        if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.tiff', '.bmp')):
            try:
                # Extraer texto de la imagen
                image = Image.open(temp_path)
                extracted_text = pytesseract.image_to_string(image, lang='spa')
                
                # Extraer fecha del texto
                if not date_from_filename:
                    date_from_filename = extract_date_from_text(extracted_text)
                
                # Determinar tipo de documento
                document_type = get_document_type(extracted_text)
                
            except Exception as e:
                print(f"Error al procesar imagen: {e}")
        
        # Si no se pudo extraer fecha, usar fecha actual
        if not date_from_filename:
            date_from_filename = datetime.now().strftime('%Y-%m-%d')
        
        # Crear estructura de directorios
        year = date_from_filename[:4]
        month = date_from_filename[5:7]
        
        year_folder = os.path.join(UPLOAD_FOLDER, year)
        month_folder = os.path.join(year_folder, month)
        type_folder = os.path.join(month_folder, document_type)
        
        os.makedirs(type_folder, exist_ok=True)
        
        # Mover archivo a la ubicación final
        final_path = os.path.join(type_folder, filename)
        shutil.move(temp_path, final_path)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'date': date_from_filename,
            'type': document_type,
            'path': f"{year}/{month}/{document_type}/{filename}"
        })
    
    return jsonify({'error': 'Tipo de archivo no permitido'}), 400

@app.route('/documents')
def get_documents():
    """Obtiene la lista de documentos organizados"""
    documents = []
    
    try:
        for year in os.listdir(UPLOAD_FOLDER):
            year_path = os.path.join(UPLOAD_FOLDER, year)
            if os.path.isdir(year_path) and year.isdigit():
                for month in os.listdir(year_path):
                    month_path = os.path.join(year_path, month)
                    if os.path.isdir(month_path) and month.isdigit():
                        for doc_type in os.listdir(month_path):
                            type_path = os.path.join(month_path, doc_type)
                            if os.path.isdir(type_path):
                                for filename in os.listdir(type_path):
                                    file_path = os.path.join(type_path, filename)
                                    if os.path.isfile(file_path):
                                        documents.append({
                                            'filename': filename,
                                            'year': year,
                                            'month': month,
                                            'type': doc_type,
                                            'path': f"{year}/{month}/{doc_type}/{filename}",
                                            'size': os.path.getsize(file_path),
                                            'modified': datetime.fromtimestamp(os.path.getmtime(file_path)).strftime('%Y-%m-%d %H:%M:%S')
                                        })
    except Exception as e:
        print(f"Error al listar documentos: {e}")
    
    return jsonify(documents)

@app.route('/download/<path:filepath>')
def download_file(filepath):
    """Descarga un archivo específico"""
    try:
        full_path = os.path.join(UPLOAD_FOLDER, filepath)
        directory = os.path.dirname(full_path)
        filename = os.path.basename(full_path)
        return send_from_directory(directory, filename, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@app.route('/delete/<path:filepath>', methods=['DELETE'])
def delete_file(filepath):
    """Elimina un archivo específico"""
    try:
        full_path = os.path.join(UPLOAD_FOLDER, filepath)
        if os.path.exists(full_path):
            os.remove(full_path)
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Archivo no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/stats')
def get_stats():
    """Obtiene estadísticas de documentos"""
    stats = {
        'total_documents': 0,
        'by_year': {},
        'by_type': {},
        'by_month': {}
    }
    
    try:
        for year in os.listdir(UPLOAD_FOLDER):
            year_path = os.path.join(UPLOAD_FOLDER, year)
            if os.path.isdir(year_path) and year.isdigit():
                year_count = 0
                for month in os.listdir(year_path):
                    month_path = os.path.join(year_path, month)
                    if os.path.isdir(month_path) and month.isdigit():
                        month_count = 0
                        for doc_type in os.listdir(month_path):
                            type_path = os.path.join(month_path, doc_type)
                            if os.path.isdir(type_path):
                                type_count = len([f for f in os.listdir(type_path) if os.path.isfile(os.path.join(type_path, f))])
                                month_count += type_count
                                year_count += type_count
                                
                                if doc_type in stats['by_type']:
                                    stats['by_type'][doc_type] += type_count
                                else:
                                    stats['by_type'][doc_type] = type_count
                        
                        if month in stats['by_month']:
                            stats['by_month'][month] += month_count
                        else:
                            stats['by_month'][month] = month_count
                
                stats['by_year'][year] = year_count
                stats['total_documents'] += year_count
                
    except Exception as e:
        print(f"Error al calcular estadísticas: {e}")
    
    return jsonify(stats)

if __name__ == '__main__':
    print(f"🚀 Iniciando aplicación Synology Document Manager")
    print(f"📁 Volumen configurado: {SYNOLOGY_VOLUME}")
    print(f"📂 Carpeta de documentos: {UPLOAD_FOLDER}")
    print(f"🌐 Servidor disponible en: http://192.168.1.170:7000")
    
    app.run(host='0.0.0.0', port=7000, debug=True)

