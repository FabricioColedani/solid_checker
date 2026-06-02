import os
import sys
import re
import ast

# ==========================================
# REGLAS Y PATRONES PARA JS / TS
# ==========================================
# Detecta definiciones de clases en JS/TS
JS_CLASS_RE = re.compile(r'class\s+(\w+)')
# Detecta métodos comunes (ej: miMetodo(args) { )
JS_METHOD_RE = re.compile(r'(?:async\s+)?(?:public|private|protected\s+)?\w+\s*\([^)]*\)\s*\{')
# Detecta bloques condicionales 'if'
JS_IF_RE = re.compile(r'\bif\s*\(|else\s+if\s*\(')
# Detecta errores de falta de implementación (común en LSP)
JS_LSP_RE = re.compile(r'new\s+Error\s*\(\s*[\'"`](NotImplemented|Method not implemented)')

def analyze_js_ts(filepath):
    """Analiza archivos JavaScript y TypeScript usando Regex Estructurado"""
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    content = "".join(lines)
    
    # 1. Análisis de Clases y SRP / LSP
    # Dividimos el archivo burdamente por clases para analizar su contexto
    classes = JS_CLASS_RE.split(content)
    if len(classes) > 1:
        # El split nos da: [codigo_antes, nombre_clase1, codigo_clase1, nombre_clase2, ...]
        for i in range(1, len(classes), i+1):
            if i >= len(classes): break
            class_name = classes[i]
            class_body = classes[i+1] if i+1 < len(classes) else ""
            
            # Contar métodos en el cuerpo de la clase
            methods = JS_METHOD_RE.findall(class_body)
            if len(methods) > 10:
                print(f"[SRP Alerta] Clase '{class_name}' en {filepath} tiene demasiados métodos ({len(methods)}). ¿Está haciendo más de una cosa?")
            
            # Buscar violaciones de LSP dentro de la clase
            if JS_LSP_RE.search(class_body):
                print(f"[LSP Alerta] Se detectó un 'NotImplementedError' o similar dentro de la clase '{class_name}' en {filepath}. Podría violar LSP.")

    # 2. Análisis de OCP (Búsqueda de funciones globales o métodos con exceso de IFs)
    # Buscamos por bloques de funciones/métodos
    # Como aproximación segura, analizamos el archivo por ventanas de exceso de condicionales
    for num_linea, line in enumerate(lines, 1):
        if JS_IF_RE.search(line):
            # Verificamos si en las próximas 30 líneas hay una acumulación masiva de condicionales
            contexto = "".join(lines[num_linea-1 : num_linea + 30])
            if len(JS_IF_RE.findall(contexto)) > 4:
                print(f"[OCP Alerta] Alta densidad de condicionales cerca de la línea {num_linea} en {filepath}. Considera usar polimorfismo.")
                # Saltamos unas líneas para no repetir la alerta en el mismo bloque
                num_linea += 20 

# ==========================================
# ANALIZADOR NATIVO PARA PYTHON
# ==========================================
class PythonSOLIDChecker(ast.NodeVisitor):
    def __init__(self, filename):
        self.filename = filename
        self.current_class = None

    def visit_ClassDef(self, node):
        self.current_class = node.name
        num_methods = len([n for n in node.body if isinstance(n, ast.FunctionDef)])
        if num_methods > 10:
            print(f"[SRP Alerta] Clase '{node.name}' en {self.filename} tiene demasiados métodos ({num_methods}).")
        self.generic_visit(node)
        self.current_class = None

    def visit_FunctionDef(self, node):
        ifs_count = sum(1 for child in ast.walk(node) if isinstance(child, ast.If))
        if ifs_count > 4 and self.current_class:
            print(f"[OCP Alerta] Método '{node.name}' en la clase '{self.current_class}' ({self.filename}) tiene muchos condicionales ({ifs_count}).")
        
        for stmt in node.body:
            if isinstance(stmt, ast.Raise) and isinstance(stmt.exc, ast.Name) and stmt.exc.id == 'NotImplementedError':
                print(f"[LSP Alerta] Método '{node.name}' en '{self.current_class}' ({self.filename}) lanza 'NotImplementedError'.")
        self.generic_visit(node)

def analyze_python(filepath):
    with open(filepath, "r", encoding="utf-8") as source:
        try:
            tree = ast.parse(source.read())
            checker = PythonSOLIDChecker(filepath)
            checker.visit(tree)
        except SyntaxError:
            print(f"[Error] Error de sintaxis en el archivo Python: {filepath}")

# ==========================================
# ORQUESTADOR PRINCIPAL
# ==========================================
def scan_project(directory):
    print(f"Iniciando escaneo SOLID Multi-lenguaje en: {directory}")
    print("Soportando: .py, .js, .ts, .jsx, .tsx")
    print("="*60)
    
    for root, _, files in os.walk(directory):
        for file in files:
            filepath = os.path.join(root, file)
            # Evitar escanear las dependencias de node u objetos ocultos
            if "node_modules" in filepath or file.startswith("."):
                continue
                
            if file.endswith(".py") and file != "multi_solid_checker.py":
                analyze_python(filepath)
            elif file.endswith((".js", ".ts", ".jsx", ".tsx")):
                analyze_js_ts(filepath)
                
    print("="*60)
    print("Escaneo finalizado.")

if __name__ == "__main__":
    target_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    scan_project(target_dir)