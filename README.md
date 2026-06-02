# 🛡️ SOLID Principles Code Auditor v2.0

Un analizador estático avanzado y **multilenguaje** en Python diseñado para escanear código en busca de **olores de código (code smells)** que sugieran posibles violaciones a los **5 principios SOLID**.

✨ **Características principales:**
- 🌍 **Multilenguaje:** Python, JavaScript, TypeScript, JSX, TSX (extensible a Java, C#)
- 🎯 **5 principios SOLID completos:** Ahora incluye ISP y DIP
- 📊 **Múltiples formatos de reporte:** Terminal, JSON, HTML interactivo
- ⚙️ **Altamente configurable:** Umbrales personalizables
- 📈 **Métricas avanzadas:** Métodos, atributos, complejidad
- 🔧 **CLI mejorado:** Argumentos flexibles y salida estructurada

---

## 🚀 ¿Qué principios detecta?

Este auditor automatiza la detección de violaciones SOLID:

###  **S - Single Responsibility Principle (Responsabilidad Única)**
- Detecta clases con demasiados métodos (configurable, default: 10)
- Sugiere dividir la clase en componentes más especializados
- Ejemplo: `UserSystemManager` con métodos de BD, email, logs, etc.

###  **O - Open/Closed Principle (Abierto/Cerrado)**
- Identifica métodos con exceso de condicionales (if/elif)
- Recomienda usar Strategy pattern, polimorfismo o pattern matching
- Ejemplo: Método `calculate_tax()` con 5+ if/elif por estado

###  **L - Liskov Substitution Principle (Sustitución de Liskov)**
- Detecta métodos que lanzan `NotImplementedError` o `Method not implemented`
- Alerta si rompen el contrato de la clase padre
- Ejemplo: Clase `Circle` que hereda de `Shape` pero no implementa área

###  **I - Interface Segregation Principle (Segregación de Interfaces)**
- Identifica interfaces/clases abstractas con demasiados métodos
- Detecta métodos con excesivos parámetros (default: 5+)
- Sugiere dividir en interfaces más pequeñas y focalizadas
- Ejemplo: Interface `DataProcessor` con 7+ métodos de lectura/escritura/validación

###  **D - Dependency Inversion Principle (Inversión de Dependencias)**
- Detecta imports de bajo nivel (BD, APIs, drivers) en servicios
- Recomienda usar inyección de dependencias e interfaces
- Ejemplo: `import pymongo` directo en `UserService`

---

## 🛠️ Instalación

No requiere dependencias externas. Solo Python 3.7+:

```bash
# Verificar Python
python --version

# Clonar o descargar el proyecto
git clone https://github.com/tuusuario/solid_checker.git
cd solid_checker

# Ya está listo para usar
python solid_checker_v2.py --help
```

---

## 💻 Modo de Uso

### Análisis básico (reporte en terminal)
```bash
python solid_checker_v2.py .
```

### Analizar un directorio específico
```bash
python solid_checker_v2.py ./src --verbose
```

### Generar reporte JSON
```bash
python solid_checker_v2.py ./src --format json --output report.json
```

### Generar reporte HTML interactivo
```bash
python solid_checker_v2.py ./src --format html --output report.html
```

### Usar configuración personalizada
```bash
python solid_checker_v2.py ./src --config config.json
```

### Ayuda completa
```bash
python solid_checker_v2.py --help
```

---

## 📋 Ejemplo de Salida - Terminal

```
================================================================================
                    🛡️  SOLID PRINCIPLES AUDIT REPORT
Generated: 2025-06-02T14:23:45.123456

📊 ESTADÍSTICAS GENERALES
   • Archivos analizados: 12
   • Total violaciones: 28
   • Clases detectadas: 45
   • Líneas de código: 3,250

Single Responsibility Principle (8 violations)
────────────────────────────────────────────────────────────────────────────────
  🔴 HIGH
    📄 Archivo: src/services/UserService.py:15
    ⚠️  Problema: Clase 'UserManager' tiene 15 métodos (máximo: 10).
    💡 Sugerencia: Divide la clase en múltiples clases especializadas

Open/Closed Principle (12 violations)
────────────────────────────────────────────────────────────────────────────────
  ⚠️ MEDIUM
    📄 Archivo: src/utils/payment.ts:42
    ⚠️  Problema: Función tiene 6 condicionales (máximo: 4)
    💡 Sugerencia: Refactoriza con pattern matching o Strategy pattern

Liskov Substitution Principle (4 violations)
────────────────────────────────────────────────────────────────────────────────
  🔴 HIGH
    📄 Archivo: src/models/Shape.py:28
    ⚠️  Problema: Método 'area' en 'Circle' lanza NotImplementedError
    💡 Sugerencia: Implementa completamente el método o usa ABC

Interface Segregation Principle (3 violations)
────────────────────────────────────────────────────────────────────────────────
  ⚠️ MEDIUM
    📄 Archivo: src/interfaces/DataProcessor.ts:10
    ⚠️  Problema: Interfaz 'DataProcessor' define 7 métodos
    💡 Sugerencia: Divide en interfaces más específicas

Dependency Inversion Principle (1 violation)
────────────────────────────────────────────────────────────────────────────────
  ⚠️ MEDIUM
    📄 Archivo: src/services/UserService.py:5
    ⚠️  Problema: Import de bajo nivel 'pymongo' en módulo de alto nivel
    💡 Sugerencia: Usa inyección de dependencias e interfaces

================================================================================
                           END OF REPORT
================================================================================
```

---

## ⚙️ Configuración Personalizada

Crea un archivo `config.json` en la raíz del proyecto:

```json
{
  "thresholds": {
    "max_methods_per_class": 10,
    "max_conditionals_per_method": 4,
    "max_parameters_per_method": 5,
    "max_class_attributes": 15,
    "cyclomatic_complexity_limit": 10
  },
  "languages": ["py", "js", "ts", "jsx", "tsx"],
  "exclude_dirs": ["node_modules", "__pycache__", ".git", "dist", "build"],
  "exclude_files": ["test_", ".spec.", ".test."],
  "report_format": "terminal",
  "verbose": false
}
```

### Parámetros configurables:

| Parámetro | Default | Descripción |
|-----------|---------|-------------|
| `max_methods_per_class` | 10 | Máximo de métodos permitidos en una clase |
| `max_conditionals_per_method` | 4 | Máximo de if/elif en un método |
| `max_parameters_per_method` | 5 | Máximo de parámetros en un método |
| `max_class_attributes` | 15 | Máximo de atributos en una clase |
| `languages` | py, js, ts, jsx, tsx | Lenguajes a analizar |
| `exclude_dirs` | node_modules, etc. | Directorios a ignorar |

---

## 📊 Formato JSON Report

```json
{
  "timestamp": "2025-06-02T14:23:45.123456",
  "summary": {
    "files_analyzed": 12,
    "total_violations": 28,
    "total_classes": 45,
    "total_methods": 156,
    "lines_of_code": 3250
  },
  "violations_by_principle": {
    "Single Responsibility Principle": 8,
    "Open/Closed Principle": 12,
    "Liskov Substitution Principle": 4,
    "Interface Segregation Principle": 3,
    "Dependency Inversion Principle": 1
  },
  "files": [
    {
      "file": "src/services/UserService.py",
      "language": "Python",
      "classes": 5,
      "methods": 28,
      "violations": [
        {
          "principle": "Single Responsibility Principle",
          "severity": "HIGH",
          "file": "src/services/UserService.py",
          "line": 15,
          "message": "Clase 'UserManager' tiene 15 métodos",
          "code": "UserManager",
          "suggestion": "Divide la clase en múltiples clases especializadas"
        }
      ]
    }
  ]
}
```

---

## 🎨 HTML Report

El reporte HTML es totalmente interactivo:
- 📊 Dashboard con estadísticas generales
- 🔍 Filtros por severidad
- 🎯 Visualización clara de violaciones
- 💡 Sugerencias de corrección

Genera uno con:
```bash
python solid_checker_v2.py . --format html --output report.html
open report.html
```

---

## 🔧 Casos de Uso Avanzados

### Integración en CI/CD (GitHub Actions)

```yaml
- name: SOLID Code Audit
  run: |
    python solid_checker_v2.py ./src --format json --output audit.json
    # Fail si hay violaciones críticas
    if grep -q '"CRITICAL"' audit.json; then
      exit 1
    fi
```

### Pre-commit hook

```bash
#!/bin/bash
python solid_checker_v2.py . --format json | grep -q "CRITICAL"
if [ $? -eq 0 ]; then
  echo "❌ Critical SOLID violations detected!"
  exit 1
fi
```

### Análisis solo de cambios

```bash
# Archivos modificados recientemente
git diff --name-only HEAD~1 | xargs python solid_checker_v2.py
```

---

## 📚 Mejores Prácticas

### 1. Ejecutar regularmente
```bash
# En tu proyecto
python solid_checker_v2.py ./src --verbose
```

### 2. Integrar en CI/CD
Falla el build si hay violaciones críticas o alta cantidad de violaciones

### 3. Usar como guía educativa
El checker es una herramienta para **aprender** sobre SOLID, no para ser perfectamente automático

### 4. Combinar con revisión manual
Algunas violaciones requieren juicio humano

### 5. Personalizar umbrales
Ajusta según la madurez y tamaño de tu equipo

---

## 🤝 Contribuciones

### Agregar soporte para nuevos lenguajes

Edita `solid_checker_v2.py` y crea un nuevo analizador:

```python
class JavaAnalyzer:
    def __init__(self, filepath: str, config: Dict):
        self.filepath = filepath
        self.config = config
    
    def analyze(self) -> List[Violation]:
        # Implementar lógica de análisis
        pass
```

### Mejorar detección de patrones

Contribuye con regex o parsers mejorados para detectar violaciones más precisas.

---

## 📄 Licencia

MIT License - Libre para usar, modificar y distribuir

---

## 🙏 Agradecimientos

Inspirado en:
- Uncle Bob (Robert C. Martin) - SOLID principles
- SonarQube - Code quality analysis
- ESLint, Pylint - Linting tools

---

## 📞 Soporte

¿Preguntas o sugerencias?
- 🐛 Abre un issue
- 💬 Discute mejoras
- 🔄 Envía un pull request

---

**¡Mejora tu código con SOLID! 🛡️✨**
