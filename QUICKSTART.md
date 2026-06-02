#!/usr/bin/env python3
"""
🚀 QUICK START GUIDE - SOLID Checker v2.0
"""

# ============================================================
# 1. INSTALACIÓN Y VERIFICACIÓN
# ============================================================
"""
Paso 1: Verificar que tienes Python 3.7+
    python --version
    # Output: Python 3.11.x

Paso 2: El checker solo usa la librería estándar
    ✅ Sin dependencias externas necesarias
"""

# ============================================================
# 2. COMANDOS BÁSICOS
# ============================================================

# a) Escanear directorio actual
# $ python solid_checker_v2.py

# b) Escanear un directorio específico
# $ python solid_checker_v2.py ./src

# c) Ver todas las opciones
# $ python solid_checker_v2.py --help

# ============================================================
# 3. REPORTES EN DIFERENTES FORMATOS
# ============================================================

# Terminal (por defecto, colorido y interactivo)
# $ python solid_checker_v2.py ./src

# JSON (para parsear/automatizar)
# $ python solid_checker_v2.py ./src --format json -o report.json

# HTML (bonito, para presentar a stakeholders)
# $ python solid_checker_v2.py ./src --format html -o report.html
# Luego abre report.html en tu navegador

# ============================================================
# 4. PERSONALIZAR UMBRALES
# ============================================================

# Crear config.json con tus valores:
config_example = {
    "thresholds": {
        "max_methods_per_class": 12,      # Tu equipo acepta 12 métodos
        "max_conditionals_per_method": 5,  # Hasta 5 if/elif
        "max_parameters_per_method": 6,
    },
    "languages": ["py", "js", "ts"],
    "exclude_dirs": ["node_modules", "__pycache__"],
}

# Usar configuración personalizada
# $ python solid_checker_v2.py ./src --config config.json

# ============================================================
# 5. MODO VERBOSE (para debugging)
# ============================================================

# Ver qué archivos se están analizando
# $ python solid_checker_v2.py ./src --verbose -v

# ============================================================
# 6. EJEMPLOS POR PRINCIPIO SOLID
# ============================================================

# SRP - Single Responsibility Principle
# El checker alerta si una clase tiene > 10 métodos

# OCP - Open/Closed Principle
# El checker alerta si un método tiene > 4 if/elif

# LSP - Liskov Substitution Principle
# El checker alerta si lanza NotImplementedError

# ISP - Interface Segregation Principle
# El checker alerta si interfaz tiene > 6 métodos
# O si un método tiene > 5 parámetros

# DIP - Dependency Inversion Principle
# El checker alerta si importas pymongo, requests, etc directo
# en servicios (deberías inyectarlos)

# ============================================================
# 7. INTEGRACIÓN EN CI/CD (GitHub Actions)
# ============================================================

# .github/workflows/solid-audit.yml
ci_example = """
name: SOLID Code Audit
on: [push, pull_request]

jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      
      - name: Run SOLID Checker
        run: |
          python solid_checker_v2.py ./src --format json -o audit.json
          
          # Mostrar resultado
          cat audit.json
          
          # Fallar si hay críticas
          if grep -q '"CRITICAL"' audit.json; then
            echo "❌ Critical violations found!"
            exit 1
          fi
"""

# ============================================================
# 8. PRE-COMMIT HOOK
# ============================================================

# .git/hooks/pre-commit (ejecutar antes de hacer commit)

pre_commit_example = """
#!/bin/bash
echo "🔍 Running SOLID Checker..."

python solid_checker_v2.py . --format json > /tmp/audit.json

if grep -q '"CRITICAL"' /tmp/audit.json; then
    echo "❌ Critical SOLID violations detected!"
    echo "Fix them before committing"
    exit 1
fi

if [ $(grep -o '"CRITICAL"\\|"HIGH"' /tmp/audit.json | grep -c 'HIGH') -gt 5 ]; then
    echo "⚠️ Too many HIGH severity violations"
    exit 1
fi

echo "✅ SOLID Check passed!"
exit 0
"""

# ============================================================
# 9. COMPARAR ANTES VS DESPUÉS
# ============================================================

"""
Antes de refactorizar:
    $ python solid_checker_v2.py ./src -f json -o before.json

Fazer cambios...

Después de refactorizar:
    $ python solid_checker_v2.py ./src -f json -o after.json

Comparar:
    $ diff before.json after.json
"""

# ============================================================
# 10. ARCHIVO ACTUAL VS NUEVO - MIGRACIÓN
# ============================================================

"""
Si usabas solid_checker.py (v1), aquí está el mapeo:

ANTIGUO: python solid_checker.py ./src
NUEVO:   python solid_checker_v2.py ./src

ANTIGUO: No tenía formato JSON
NUEVO:   python solid_checker_v2.py ./src --format json

ANTIGUO: No tenía reporte HTML
NUEVO:   python solid_checker_v2.py ./src --format html

ANTIGUO: No detectaba ISP y DIP
NUEVO:   Detecta los 5 principios SOLID completos

ANTIGUO: Configuración hardcodeada
NUEVO:   config.json personalizable

ANTIGUO: Solo Python y JS/TS básico
NUEVO:   Mejores parsers + extensible a Java, C#, etc
"""

# ============================================================
# 11. TIPS Y TRUCOS
# ============================================================

"""
✅ Ejecutar después de cada cambio grande:
    python solid_checker_v2.py ./src

✅ Pasar el reporte a tu equipo:
    python solid_checker_v2.py ./src -f html -o audit_$(date +%Y%m%d).html

✅ Ignorar directorios específicos:
    Edita config.json y agrega a "exclude_dirs"

✅ Solo analizar archivos nuevos:
    git diff --name-only HEAD~1 | xargs python solid_checker_v2.py

✅ Detectar regresiones en CI/CD:
    Compara reporte anterior con el nuevo

✅ Aprender de violaciones:
    Lee las sugerencias (💡) para entender qué mejorar
"""

# ============================================================
# 12. PROBLEMAS COMUNES
# ============================================================

problem_solutions = {
    "No detecta mis archivos TS": 
        "Asegúrate que config.json incluya 'ts' en 'languages'",
    
    "Demasiadas falsas alarmas":
        "Ajusta los umbrales en config.json (aumenta max_methods_per_class, etc)",
    
    "¿Cómo ignoro una violación específica?":
        "Refactoriza el código. El checker está para mejorar el diseño.",
    
    "¿Por qué alerta sobre mi librería externa?":
        "Es normal. El checker señala que importas bajo nivel. Usa inyección de dependencias.",
    
    "El HTML no se ve bien":
        "Abrelo en un navegador moderno (Chrome, Firefox, Edge)",
}

# ============================================================
# 13. PRÓXIMOS PASOS
# ============================================================

next_steps = """
1. 📖 Lee el README_V2.md completo
2. 🏃 Ejecuta: python solid_checker_v2.py . --verbose
3. 📊 Genera un reporte HTML
4. 🎯 Elige las 3 violaciones más críticas
5. 🔧 Refactoriza basándote en las sugerencias
6. ✅ Ejecuta de nuevo y compara
7. 🚀 Integra en tu CI/CD
8. 📚 Aprende más sobre SOLID (ver Enlaces útiles abajo)

ENLACES ÚTILES:
   • Clean Code - Robert C. Martin (Uncle Bob)
   • SOLID Principles - https://en.wikipedia.org/wiki/SOLID
   • Design Patterns - Gang of Four
"""

print(next_steps)
