#!/usr/bin/env python3
"""
🎯 EJEMPLOS DE USO - Casos de Uso Reales
"""

print("""
╔═══════════════════════════════════════════════════════════════════════════╗
║              🎯 EJEMPLOS DE USO - SOLID CHECKER v2.0                     ║
╚═══════════════════════════════════════════════════════════════════════════╝


📌 1. ANÁLISIS BÁSICO - Ejecutar en tu proyecto
─────────────────────────────────────────────────────────────────────────────

$ cd mi_proyecto
$ python solid_checker_v2.py .

OUTPUT:
  🔍 Iniciando escaneo SOLID multilenguaje...
  📂 Directorio: .
  🎯 Lenguajes soportados: py, js, ts, jsx, tsx
  
  ================================================================================
  🛡️  SOLID PRINCIPLES AUDIT REPORT
  ...


📌 2. REPORTE EN JSON - Para automatización y CI/CD
─────────────────────────────────────────────────────────────────────────────

$ python solid_checker_v2.py ./src --format json -o audit.json

# Luego procesar programáticamente:
$ python -c "
import json
with open('audit.json') as f:
    report = json.load(f)
    print(f\"Violaciones totales: {report['summary']['total_violations']}\")
    for principle, count in report['violations_by_principle'].items():
        print(f\"  {principle}: {count}\")
"

OUTPUT:
  Violaciones totales: 28
    Single Responsibility Principle: 8
    Open/Closed Principle: 12
    ...


📌 3. REPORTE VISUAL - Para presentar a stakeholders
─────────────────────────────────────────────────────────────────────────────

$ python solid_checker_v2.py ./src --format html -o report.html
$ open report.html  # macOS
$ start report.html  # Windows
$ xdg-open report.html #  Linux

RESULTADO:
  ✅ Dashboard bonito con:
     - Estadísticas generales
     - Gráficos de violaciones
     - Violaciones agrupadas por principio
     - Sugerencias de corrección


📌 4. CONFIGURACIÓN PERSONALIZADA
─────────────────────────────────────────────────────────────────────────────

# Crear config.json para tu equipo:

{
  "thresholds": {
    "max_methods_per_class": 12,      ← Tu equipo permite 12 métodos
    "max_conditionals_per_method": 5, ← Hasta 5 if/elif
    "max_parameters_per_method": 6
  },
  "languages": ["py", "js", "ts"],
  "exclude_dirs": ["node_modules", "__pycache__", "venv"],
  "exclude_files": ["test_", ".spec.", ".test."],
  "report_format": "terminal",
  "verbose": false
}

$ python solid_checker_v2.py ./src --config config.json


📌 5. INTEGRACIÓN EN CI/CD - GitHub Actions
─────────────────────────────────────────────────────────────────────────────

# .github/workflows/solid-audit.yml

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
      
      - name: Check for CRITICAL violations
        run: |
          if grep -q '"CRITICAL"' audit.json; then
            echo "❌ CRITICAL SOLID violations detected!"
            exit 1
          fi
      
      - name: Comment on PR with results
        if: github.event_name == 'pull_request'
        uses: actions/github-script@v6
        with:
          script: |
            const fs = require('fs');
            const audit = JSON.parse(fs.readFileSync('audit.json'));
            const comment = \`
            ## 🛡️ SOLID Audit Results
            
            - Files: \${audit.summary.files_analyzed}
            - Violations: \${audit.summary.total_violations}
            - Classes: \${audit.summary.total_classes}
            \`;
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: comment
            });


📌 6. PRE-COMMIT HOOK - Prevenir commits problemáticos
─────────────────────────────────────────────────────────────────────────────

# .git/hooks/pre-commit (permisos: chmod +x)

#!/bin/bash
echo "🔍 Running SOLID Checker..."

python solid_checker_v2.py . --format json > /tmp/audit.json

# Fallar si hay violaciones críticas
if grep -q '"CRITICAL"' /tmp/audit.json; then
    echo "❌ CRITICAL violations detected!"
    exit 1
fi

# Advertencia si hay muchas altas
HIGH=$(grep -o '"HIGH"' /tmp/audit.json | wc -l)
if [ "$HIGH" -gt 5 ]; then
    echo "⚠️  Muchas violaciones HIGH ($HIGH)"
    read -p "¿Continuar? (y/n)" -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "✅ SOLID Check passed!"
exit 0


📌 7. ANÁLISIS ANTES/DESPUÉS - Refactorización
─────────────────────────────────────────────────────────────────────────────

# Antes de refactorizar
$ python solid_checker_v2.py ./src -f json -o before.json

# ... hace cambios ...

# Después de refactorizar
$ python solid_checker_v2.py ./src -f json -o after.json

# Comparar mejoras
$ python -c "
import json

with open('before.json') as f:
    before = json.load(f)

with open('after.json') as f:
    after = json.load(f)

before_total = before['summary']['total_violations']
after_total = after['summary']['total_violations']

print(f'❌ Antes: {before_total} violaciones')
print(f'✅ Después: {after_total} violaciones')
print(f'📊 Mejora: {before_total - after_total} menos violaciones')
"

OUTPUT:
  ❌ Antes: 28 violaciones
  ✅ Después: 15 violaciones
  📊 Mejora: 13 menos violaciones


📌 8. ANALIZAR SOLO ARCHIVOS ESPECÍFICOS
─────────────────────────────────────────────────────────────────────────────

# Solo archivos de servicio
$ python solid_checker_v2.py ./src/services

# Archivos modificados en último commit
$ git diff --name-only HEAD~1 | xargs python solid_checker_v2.py

# Archivos en rama actual (vs main)
$ git diff --name-only main | xargs python solid_checker_v2.py


📌 9. VERBOSE MODE - Ver qué se está analizando
─────────────────────────────────────────────────────────────────────────────

$ python solid_checker_v2.py . --verbose

OUTPUT:
  🔍 Iniciando escaneo SOLID multilenguaje...
  📂 Directorio: .
  🎯 Lenguajes soportados: py, js, ts
  
     📄 Analyzing: ./src/services/user.py
     📄 Analyzing: ./src/controllers/user.ts
     📄 Analyzing: ./src/models/order.py
     📄 Analyzing: ./src/utils/helpers.ts
     ...


📌 10. GENERAR REPORTES HISTÓRICOS - Trackear progreso
─────────────────────────────────────────────────────────────────────────────

# Script para guardar reportes diarios

#!/bin/bash
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
python solid_checker_v2.py ./src -f json -o "reports/audit_\${TIMESTAMP}.json"
python solid_checker_v2.py ./src -f html -o "reports/audit_\${TIMESTAMP}.html"

# Luego graficar tendencias
python -c "
import glob
import json

reports = sorted(glob.glob('reports/audit_*.json'))
for report_file in reports:
    with open(report_file) as f:
        data = json.load(f)
        violations = data['summary']['total_violations']
        timestamp = report_file.split('_')[1]
        print(f'{timestamp}: {violations} violaciones')
"


📌 11. CONFIGURACIÓN PARA EQUIPOS
─────────────────────────────────────────────────────────────────────────────

# config.json - Nivel bajo (startup/equipo pequeño)
{
  "thresholds": {
    "max_methods_per_class": 15,
    "max_conditionals_per_method": 6,
    "max_parameters_per_method": 7
  }
}

# config.json - Nivel medio (empresa establecida)
{
  "thresholds": {
    "max_methods_per_class": 10,
    "max_conditionals_per_method": 4,
    "max_parameters_per_method": 5
  }
}

# config.json - Nivel alto (FAANG/Proptech)
{
  "thresholds": {
    "max_methods_per_class": 8,
    "max_conditionals_per_method": 3,
    "max_parameters_per_method": 4
  }
}


📌 12. EDUCACIÓN Y CODE REVIEW
─────────────────────────────────────────────────────────────────────────────

# Usar en reuniones de código

"Hey equipo, ejecutemos el SOLID Checker para ver qué mejoras podemos hacer"

$ python solid_checker_v2.py . -f html

Luego revisar en grupo:
1. ¿Por qué esta clase viola SRP?
2. ¿Cómo podemos dividirla?
3. ¿Qué patrón de diseño ayudaría con OCP?
4. ¿Cómo inyectamos esta dependencia?


📌 13. SETUP WIZARD - Configuración interactiva
─────────────────────────────────────────────────────────────────────────────

$ python setup_wizard.py

The wizard te hará preguntas:
  1️⃣  Umbrales de detección (métodos, condicionales, etc.)
  2️⃣  Lenguajes a analizar
  3️⃣  Directorios a excluir
  4️⃣  Patrones de archivos a excluir
  5️⃣  Preferencias de reportes

Se genera:
  ✅ config.json personalizado
  ✅ Scripts auxiliares en /scripts


📌 14. EXTENSIÓN PARA NUEVOS LENGUAJES
─────────────────────────────────────────────────────────────────────────────

# Crear analizador para Java en solid_checker_v2.py

class JavaAnalyzer:
    def __init__(self, filepath: str, config: Dict):
        self.filepath = filepath
        self.config = config
        self.violations = []
    
    def analyze(self) -> List[Violation]:
        # Implementar lógica de análisis
        with open(self.filepath, 'r') as f:
            content = f.read()
        
        # Detectar clases, métodos, etc.
        # ... tu lógica aquí ...
        
        return self.violations

# Luego en SOLIDChecker._analyze_file():
elif ext == "java":
    self._analyze_java(filepath)

def _analyze_java(self, filepath: str):
    analyzer = JavaAnalyzer(filepath, self.config)
    violations = analyzer.analyze()
    # ... procesar resultados ...


═══════════════════════════════════════════════════════════════════════════════
                            ✨ ¡Listo para empezar!
═══════════════════════════════════════════════════════════════════════════════
""")
