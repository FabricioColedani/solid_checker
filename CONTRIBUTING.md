# 🤝 CONTRIBUTING - SOLID Checker v2.0

Gracias por tu interés en mejorar el SOLID Checker! Aquí está cómo puedes contribuir.

## 🚀 Empezar a Contribuir

### 1. Fork y Clonar
```bash
# Fork el proyecto en GitHub
git clone https://github.com/tuusuario/solid_checker.git
cd solid_checker
```

### 2. Crear rama para tu feature
```bash
git checkout -b feature/mi-mejora
```

### 3. Hacer cambios
```bash
# Edita archivos...
```

### 4. Probar tus cambios
```bash
python solid_checker_v2.py . --verbose
```

### 5. Commit y Push
```bash
git add .
git commit -m "✨ Agregar soporte para Java"
git push origin feature/mi-mejora
```

### 6. Abrir Pull Request
Ve a GitHub y abre un PR

---

## 📋 Tipos de Contribuciones

### 🐛 Reportar Bugs
Por favor abre un issue con:
- Descripción clara del problema
- Pasos para reproducir
- Error o output esperado vs real
- Tu entorno (SO, Python version, etc)

Ejemplo:
```
Título: SRP detection no funciona con métodos decorados

Descripción:
El checker reporta falsas alarmas para clases con métodos decorados.

Pasos:
1. Crear clase con 8 métodos decorados
2. Ejecutar python solid_checker_v2.py
3. Verifica si reporta SRP violation

Esperado: No debería reportar (son menos de 10)
Actual: Reporta violación SRP
```

### ✨ Nuevas Features
Sugiere mejoras abriendo un issue con:
- Descripción clara
- Caso de uso
- Implementación sugerida

Ejemplo:
```
Título: Agregar detección de complejidad ciclomática

Descripción:
Detectar métodos con complejidad ciclomática > 10.

Caso de uso:
Complementa OCP detection con métrica de complejidad.

Implementación:
Usar librería radon o conteo manual de paths.
```

### 📚 Documentación
Mejoras en README, ejemplos, guías:
- Errores de typo
- Ejemplos más claros
- Documentación en otros idiomas
- Guías de troubleshooting

### 🌍 Soporte para Nuevos Lenguajes
¿Quieres agregar soporte para Java, C#, Go, etc?

Sigue esta estructura:

```python
class JavaAnalyzer:
    """Analizador para archivos Java"""
    
    def __init__(self, filepath: str, config: Dict):
        self.filepath = filepath
        self.config = config
        self.violations: List[Violation] = []
        
    def analyze(self) -> List[Violation]:
        """Ejecuta el análisis completo"""
        # Leer archivo
        with open(self.filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Implementar análisis
        self._analyze_srp(content)
        self._analyze_ocp(content)
        self._analyze_lsp(content)
        self._analyze_isp(content)
        self._analyze_dip(content)
        
        return self.violations
    
    def _analyze_srp(self, content: str):
        # Detectar clases con muchos métodos
        pass
    
    # ... más métodos ...
```

### 🔧 Mejorar Análisis Existente
- Mejores regex para JS/TS
- Mejor AST parsing para Python
- Detección de más patrones
- Reducir false positives

---

## 💻 Guía de Código

### Estilo
- Python 3.7+ compatible
- Type hints deseable
- Docstrings en formato Google
- Máximo 100 caracteres por línea

### Estructura
```python
# 1. Imports
import os
from typing import Dict, List
from dataclasses import dataclass

# 2. Constants
MAX_METHODS = 10

# 3. Enums
class ViolationType(Enum):
    SRP = "Single Responsibility"

# 4. Classes
class MyAnalyzer:
    """Docstring con descripción"""
    
    def method(self) -> str:
        """Docstring con tipo de retorno"""
        pass

# 5. Functions
def helper_function() -> int:
    """Docstring para funciones"""
    pass
```

### Añadir Nuevas Violaciones

```python
# En ViolationType enum
class ViolationType(Enum):
    # ... existentes ...
    MCP = "Method Complexity"  # NEW

# En el analyzer
violation = Violation(
    principle=ViolationType.MCP,
    severity=Severity.MEDIUM,
    file=filepath,
    line=node.lineno,
    message=f"Método tiene complejidad ciclomática de {complexity}",
    code="complex_method",
    suggestion="Considera refactorizar usando helper methods"
)
self.violations.append(violation)
```

---

## 🧪 Testing

### Ejecutar Tests Manuales
```bash
# Analizar archivo de test
python solid_checker_v2.py test_back.py

# Generar reportes en todos los formatos
python solid_checker_v2.py . --format terminal
python solid_checker_v2.py . --format json -o test.json
python solid_checker_v2.py . --format html -o test.html
```

### Crear Test Cases
Agrega al archivo de test correspondiente:

```python
# test_back.py - Agregar nuevo test
class DIPViolationExample:
    """Ejemplo de violación de DIP"""
    def __init__(self):
        import pymongo  # ❌ Bajo nivel import
        self.db = pymongo.MongoClient()
```

---

## 📦 Release Process

1. **Incrementar versión** en `solid_checker_v2.py`
   ```python
   __version__ = "2.1.0"  # Cambiar esta línea
   ```

2. **Actualizar CHANGELOG.md**
   ```markdown
   ## v2.1.0
   ### Features
   - ✨ Soporte para Java
   
   ### Fixes
   - 🐛 False positives reducidos
   ```

3. **Crear commit**
   ```bash
   git commit -m "🎉 Release v2.1.0"
   ```

4. **Crear tag**
   ```bash
   git tag v2.1.0
   git push origin v2.1.0
   ```

---

## 🎯 Roadmap

### v2.1 (Próximo)
- [ ] Soporte para Java
- [ ] Soporte para C#
- [ ] Detección de complejidad ciclomática
- [ ] Cache de análisis

### v2.2
- [ ] API REST
- [ ] Web UI
- [ ] Integración con GitHub (comments en PR)
- [ ] Más lenguajes

### v3.0
- [ ] Plug-in system
- [ ] Machine Learning para patrones
- [ ] Dashboard en tiempo real

---

## 📞 Comunicación

### Preguntas
- 💬 Abre una "Discussion" en GitHub
- 📧 Contacta a los mantenedores

### Reportar Problemas
- 🐛 Usa GitHub Issues
- Sé lo más específico posible
- Incluye reproducible example

### Sugerir Mejoras
- 💡 Abre un Issue con tag "enhancement"
- Explica el caso de uso
- Comparte tu pensamiento

---

## 🙌 Gracias!

Tus contribuciones son valiosas y ayudan a mejorar SOLID Checker para toda la comunidad.

**Contributors que han ayudado:**
- (Tu nombre aquí!) ✨

---

## 📝 Licencia

Al contribuir, aceptas que tu código se distribuya bajo la Licencia MIT.

---

## 🚀 ¡Vamos a construir un mejor SOLID Checker!
