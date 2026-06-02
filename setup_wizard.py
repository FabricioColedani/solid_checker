#!/usr/bin/env python3
"""
🛠️ SETUP WIZARD - SOLID Checker v2.0
Configura el checker para tu proyecto específico
"""

import os
import json
import sys
from pathlib import Path

def print_header():
    """Imprime el encabezado"""
    print("\n" + "="*70)
    print(" "*15 + "🛡️  SOLID CHECKER v2.0 SETUP WIZARD")
    print("="*70 + "\n")

def ask_question(question: str, default=None):
    """Pregunta al usuario y retorna su respuesta"""
    if default:
        prompt = f"{question} [{default}]: "
    else:
        prompt = f"{question}: "
    
    response = input(prompt).strip()
    return response or default

def ask_yes_no(question: str, default=True):
    """Pregunta sí/no"""
    default_str = "Y/n" if default else "y/N"
    response = input(f"{question} [{default_str}]: ").strip().lower()
    
    if response in ("y", "yes"):
        return True
    elif response in ("n", "no"):
        return False
    else:
        return default

def create_config():
    """Crea un archivo de configuración personalizado"""
    print_header()
    print("📋 Responde algunas preguntas para personalizar el checker:\n")
    
    config = {
        "thresholds": {},
        "languages": [],
        "exclude_dirs": [],
        "exclude_files": [],
        "report_format": "terminal",
        "verbose": False
    }
    
    # Thresholds
    print("1️⃣  UMBRALES DE DETECCIÓN")
    print("   (Dejar en blanco para usar valores recomendados)\n")
    
    config["thresholds"]["max_methods_per_class"] = int(ask_question(
        "   ¿Máximo de métodos por clase?", "10"
    ))
    
    config["thresholds"]["max_conditionals_per_method"] = int(ask_question(
        "   ¿Máximo de if/elif por método?", "4"
    ))
    
    config["thresholds"]["max_parameters_per_method"] = int(ask_question(
        "   ¿Máximo de parámetros por método?", "5"
    ))
    
    config["thresholds"]["max_class_attributes"] = int(ask_question(
        "   ¿Máximo de atributos por clase?", "15"
    ))
    
    # Lenguajes
    print("\n2️⃣  LENGUAJES A ANALIZAR\n")
    
    languages = ["py", "js", "ts"]
    all_languages = ["py", "js", "ts", "jsx", "tsx", "java", "cs"]
    
    print("   Lenguajes disponibles:", ", ".join(all_languages))
    print("   Seleccionados por defecto: py, js, ts\n")
    
    if ask_yes_no("   ¿Personalizar lenguajes?", False):
        config["languages"] = []
        for lang in all_languages:
            if ask_yes_no(f"      ¿Incluir {lang}?", lang in languages):
                config["languages"].append(lang)
    else:
        config["languages"] = languages
    
    # Directorios excluidos
    print("\n3️⃣  DIRECTORIOS A EXCLUIR\n")
    
    default_exclude_dirs = ["node_modules", "__pycache__", ".git", "dist", "build", "venv"]
    config["exclude_dirs"] = default_exclude_dirs
    
    print("   Directorios por defecto:", ", ".join(default_exclude_dirs))
    if ask_yes_no("   ¿Agregar más directorios?", False):
        while True:
            dir_name = ask_question("   Nombre de directorio a excluir (vacío para terminar)")
            if not dir_name:
                break
            config["exclude_dirs"].append(dir_name)
    
    # Archivos excluidos
    print("\n4️⃣  PATRONES DE ARCHIVOS A EXCLUIR\n")
    
    default_exclude_files = ["test_", ".spec.", ".test."]
    config["exclude_files"] = default_exclude_files
    
    print("   Patrones por defecto:", ", ".join(default_exclude_files))
    print("   (Los archivos con estos patrones serán ignorados)")
    
    if ask_yes_no("   ¿Agregar más patrones?", False):
        while True:
            pattern = ask_question("   Patrón de archivo a excluir (vacío para terminar)")
            if not pattern:
                break
            config["exclude_files"].append(pattern)
    
    # Reportes
    print("\n5️⃣  PREFERENCIAS DE REPORTES\n")
    
    print("   Formatos disponibles: terminal, json, html")
    config["report_format"] = ask_question("   ¿Formato por defecto?", "terminal")
    
    config["verbose"] = ask_yes_no("   ¿Modo verbose por defecto?", False)
    
    return config

def create_setup_scripts(project_path: str):
    """Crea scripts auxiliares"""
    
    # Script para analizar
    analyze_script = """#!/bin/bash
# Script para ejecutar SOLID Checker
python solid_checker_v2.py ./src --config config.json --verbose
"""
    
    analyze_script_win = """@echo off
REM Script para ejecutar SOLID Checker en Windows
python solid_checker_v2.py ./src --config config.json --verbose
pause
"""
    
    # Pre-commit hook
    pre_commit_hook = """#!/bin/bash
# Pre-commit hook para SOLID Checker
echo "🔍 Running SOLID Checker..."

# Analizar cambios
python solid_checker_v2.py . --format json > /tmp/audit.json

# Contar violaciones
HIGH_COUNT=$(grep -o '"HIGH"' /tmp/audit.json | wc -l)
CRITICAL_COUNT=$(grep -o '"CRITICAL"' /tmp/audit.json | wc -l)

if [ "$CRITICAL_COUNT" -gt 0 ]; then
    echo "❌ CRITICAL violations found! Fix before committing."
    exit 1
fi

if [ "$HIGH_COUNT" -gt 5 ]; then
    echo "⚠️ Too many HIGH violations ($HIGH_COUNT). Consider fixing..."
fi

echo "✅ SOLID Check passed!"
exit 0
"""
    
    scripts_dir = os.path.join(project_path, "scripts")
    os.makedirs(scripts_dir, exist_ok=True)
    
    # Crear scripts
    with open(os.path.join(scripts_dir, "analyze.sh"), "w") as f:
        f.write(analyze_script)
    
    with open(os.path.join(scripts_dir, "analyze.bat"), "w") as f:
        f.write(analyze_script_win)
    
    with open(os.path.join(scripts_dir, "pre-commit"), "w") as f:
        f.write(pre_commit_hook)
    
    print(f"   ✅ Scripts creados en: {scripts_dir}/")

def main():
    """Función principal"""
    print_header()
    print("Este wizard te ayudará a configurar SOLID Checker v2.0\n")
    
    # Detectar si existe un proyecto
    project_root = "."
    if os.path.exists("./src"):
        project_root = "."
        print("✅ Detectado proyecto con carpeta ./src")
    elif os.path.exists("./app"):
        print("✅ Detectado proyecto con carpeta ./app")
    else:
        print("⚠️  No se detectó estructura de proyecto estándar")
        print("   Continuando con configuración general...\n")
    
    # Crear config
    config = create_config()
    
    # Guardar config
    config_file = os.path.join(project_root, "config.json")
    with open(config_file, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Archivo config.json creado: {config_file}")
    
    # Crear scripts auxiliares
    print("\n🔨 Creando scripts auxiliares...")
    try:
        create_setup_scripts(project_root)
    except Exception as e:
        print(f"   ⚠️  No se pudieron crear scripts: {e}")
    
    # Resumen
    print("\n" + "="*70)
    print("✨ CONFIGURACIÓN COMPLETADA\n")
    print("📋 Configuración guardada en: config.json")
    print("\n🚀 Próximos pasos:\n")
    print("   1. Ejecutar análisis:")
    print("      $ python solid_checker_v2.py . --config config.json\n")
    print("   2. Ver reporte HTML:")
    print("      $ python solid_checker_v2.py . -f html -o report.html\n")
    print("   3. Configurar CI/CD con los resultados JSON\n")
    print("   4. Leer la documentación: README_V2.md\n")
    print("="*70)
    
    # Mostrar config creada
    print("\n📝 Configuración creada:\n")
    print(json.dumps(config, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelado")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
