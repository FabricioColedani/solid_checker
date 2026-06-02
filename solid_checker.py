import ast
import os
import sys

class SOLIDChecker(ast.NodeVisitor):
    def __init__(self, filename):
        self.filename = filename
        self.current_class = None

    def visit_ClassDef(self, node):
        self.current_class = node.name
        num_methods = len([n for n in node.body if isinstance(n, ast.FunctionDef)])
        
        # 1. Alerta de Principio de Responsabilidad Única (SRP)
        if num_methods > 10:
            print(f"[SRP Alerta] Clase '{node.name}' en {self.filename} tiene demasiados métodos ({num_methods}). ¿Está haciendo más de una sola cosa?")
        
        self.generic_visit(node)
        self.current_class = None

    def visit_FunctionDef(self, node):
        # 2. Alerta de Principio Abierto/Cerrado (OCP)
        # Contamos cuántas ramas condicionales hay en un solo método
        ifs_count = 0
        for child in ast.walk(node):
            if isinstance(child, ast.If):
                ifs_count += 1
        
        if ifs_count > 4 and self.current_class:
            print(f"[OCP Alerta] Método '{node.name}' en la clase '{self.current_class}' tiene mucha lógica condicional ({ifs_count} 'if'). Considera usar polimorfismo o patrones de diseño.")

        # 3. Alerta de Principio de Sustitución de Liskov (LSP)
        # Si un método de una clase hijo solo lanza NotImplementedError, podría violar LSP
        for stmt in node.body:
            if isinstance(stmt, ast.Raise) and isinstance(stmt.exc, ast.Name) and stmt.exc.id == 'NotImplementedError':
                if self.current_class:
                    print(f"[LSP Alerta] Método '{node.name}' en '{self.current_class}' lanza 'NotImplementedError'. Si esta clase hereda de otra, podría estar violando LSP al romper el contrato.")

        self.generic_visit(node)

def analyze_file(filepath):
    with open(filepath, "r", encoding="utf-8") as source:
        try:
            tree = ast.parse(source.read())
            checker = SOLIDChecker(filepath)
            checker.visit(tree)
        except SyntaxError:
            print(f"[Error] No se pudo parsear el archivo {filepath} debido a un error de sintaxis.")

def scan_project(directory):
    print(f"Iniciando escaneo SOLID en: {directory}\n" + "="*50)
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(".py") and file != "solid_checker.py":
                analyze_file(os.path.join(root, file))
    print("="*50 + "\nEscaneo finalizado.")

if __name__ == "__main__":
    target_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    scan_project(target_dir)