#!/usr/bin/env python3
"""
🛡️ SOLID Principles Code Auditor v2.0
Multi-lenguaje, con reportes avanzados y detección mejorada.
Soporta: Python, JavaScript, TypeScript, Java, C#
"""

import os
import sys
import re
import ast
import json
from pathlib import Path
from typing import Dict, List, Set, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from datetime import datetime

# ==========================================
# TIPOS Y ENUMERACIONES
# ==========================================

class ViolationType(Enum):
    """Tipos de violaciones SOLID"""
    SRP = "Single Responsibility Principle"
    OCP = "Open/Closed Principle"
    LSP = "Liskov Substitution Principle"
    ISP = "Interface Segregation Principle"
    DIP = "Dependency Inversion Principle"

class Severity(Enum):
    """Nivel de severidad"""
    LOW = "⚠️ LOW"
    MEDIUM = "⚠️ MEDIUM"
    HIGH = "🔴 HIGH"
    CRITICAL = "⛔ CRITICAL"

@dataclass
class Violation:
    """Representa una violación SOLID detectada"""
    principle: ViolationType
    severity: Severity
    file: str
    line: int
    message: str
    code: str
    suggestion: str

@dataclass
class AnalysisResult:
    """Resultado del análisis de un archivo"""
    file: str
    language: str
    violations: List[Violation]
    lines_of_code: int
    classes_count: int
    methods_count: int

# ==========================================
# ANALIZADOR DE PYTHON
# ==========================================

class PythonSOLIDAnalyzer(ast.NodeVisitor):
    """Analizador avanzado para Python usando AST"""
    
    def __init__(self, filename: str, config: Dict):
        self.filename = filename
        self.config = config
        self.violations: List[Violation] = []
        self.current_class = None
        self.classes_count = 0
        self.methods_count = 0
        self.imports_from_low_level = set()
        self.current_function = None
        self.function_params = {}

    def visit_Import(self, node):
        """Detecta imports potencialmente de bajo nivel (DIP)"""
        low_level_keywords = ['db', 'orm', 'driver', 'connection', 'client', 'api', 'http']
        for alias in node.names:
            module_name = alias.name.lower()
            if any(keyword in module_name for keyword in low_level_keywords):
                self.imports_from_low_level.add(alias.name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        """Detecta 'from' imports de bajo nivel"""
        if node.module:
            low_level_keywords = ['db', 'orm', 'driver', 'connection', 'client', 'api']
            module_name = node.module.lower()
            if any(keyword in module_name for keyword in low_level_keywords):
                self.imports_from_low_level.add(node.module)
        self.generic_visit(node)

    def visit_ClassDef(self, node):
        """Analiza definiciones de clases"""
        self.classes_count += 1
        self.current_class = node.name
        
        # Extrae métodos y atributos
        methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
        attributes = [n for n in node.body if isinstance(n, ast.Assign)]
        
        num_methods = len(methods)
        num_attributes = len(attributes)
        max_methods = self.config['thresholds']['max_methods_per_class']
        max_attrs = self.config['thresholds']['max_class_attributes']
        
        # SRP: Demasiados métodos
        if num_methods > max_methods:
            self.violations.append(Violation(
                principle=ViolationType.SRP,
                severity=Severity.HIGH,
                file=self.filename,
                line=node.lineno,
                message=f"Clase '{node.name}' tiene {num_methods} métodos (máximo recomendado: {max_methods})",
                code=node.name,
                suggestion="Divide la clase en múltiples clases con responsabilidades específicas"
            ))
        
        # ISP: Clase abstracta/interfaz con demasiados métodos
        is_abstract = any(
            isinstance(base, ast.Name) and 'Abstract' in base.id 
            for base in node.bases
        )
        if is_abstract and num_methods > 5:
            self.violations.append(Violation(
                principle=ViolationType.ISP,
                severity=Severity.MEDIUM,
                file=self.filename,
                line=node.lineno,
                message=f"Clase abstracta/interfaz '{node.name}' define {num_methods} métodos",
                code=node.name,
                suggestion="Divide la interfaz en interfaces más pequeñas y específicas"
            ))
        
        # Analiza métodos individuales
        for method in methods:
            self.visit_FunctionDef(method)
        
        self.current_class = None
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        """Analiza definiciones de funciones/métodos"""
        self.methods_count += 1
        self.current_function = node.name
        
        # Cuenta condicionales (OCP)
        ifs_count = sum(1 for _ in ast.walk(node) if isinstance(_, ast.If))
        max_cond = self.config['thresholds']['max_conditionals_per_method']
        
        if ifs_count > max_cond and self.current_class:
            severity = Severity.MEDIUM if ifs_count <= max_cond + 3 else Severity.HIGH
            self.violations.append(Violation(
                principle=ViolationType.OCP,
                severity=severity,
                file=self.filename,
                line=node.lineno,
                message=f"Método '{node.name}' tiene {ifs_count} condicionales (máximo: {max_cond})",
                code=node.name,
                suggestion="Usa Strategy pattern, polymorphism o pattern matching en lugar de múltiples if/elif"
            ))
        
        # LSP: Métodos que lanzan NotImplementedError
        for stmt in ast.walk(node):
            if isinstance(stmt, ast.Raise):
                if isinstance(stmt.exc, ast.Call):
                    if isinstance(stmt.exc.func, ast.Name):
                        if stmt.exc.func.id == 'NotImplementedError' and self.current_class:
                            self.violations.append(Violation(
                                principle=ViolationType.LSP,
                                severity=Severity.HIGH,
                                file=self.filename,
                                line=stmt.lineno,
                                message=f"Método '{node.name}' en '{self.current_class}' lanza NotImplementedError",
                                code=node.name,
                                suggestion="Implementa el método o usa una clase abstracta con ABC"
                            ))
        
        # Cuenta parámetros (para ISP indirecto)
        num_params = len(node.args.args)
        max_params = self.config['thresholds']['max_parameters_per_method']
        if num_params > max_params:
            self.violations.append(Violation(
                principle=ViolationType.ISP,
                severity=Severity.LOW,
                file=self.filename,
                line=node.lineno,
                message=f"Método '{node.name}' tiene {num_params} parámetros (máximo: {max_params})",
                code=node.name,
                suggestion="Agrupa parámetros en un objeto o usa Data Transfer Object (DTO)"
            ))
        
        self.generic_visit(node)

# ==========================================
# ANALIZADOR DE JAVASCRIPT/TYPESCRIPT
# ==========================================

class JSTypeScriptAnalyzer:
    """Analizador mejorado para JS/TS basado en patterns avanzados"""
    
    def __init__(self, filepath: str, config: Dict):
        self.filepath = filepath
        self.config = config
        self.violations: List[Violation] = []
        self.lines: List[str] = []
        self.classes_count = 0
        self.methods_count = 0
        
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            self.content = f.read()
            self.lines = self.content.split('\n')

    def analyze(self) -> List[Violation]:
        """Ejecuta el análisis completo"""
        self._analyze_srp()
        self._analyze_ocp()
        self._analyze_lsp()
        self._analyze_isp()
        self._analyze_dip()
        return self.violations

    def _analyze_srp(self):
        """Detecta violaciones de SRP (demasiados métodos)"""
        # Regex mejorado para clases
        class_pattern = r'(?:export\s+)?(?:abstract\s+)?class\s+(\w+)(?:\s+extends\s+\w+)?(?:\s+implements\s+[\w\s,]+)?\s*\{'
        
        for match in re.finditer(class_pattern, self.content):
            class_name = match.group(1)
            class_start = match.start()
            
            # Busca el cierre de la clase
            class_end = self._find_block_end(self.content, class_start + self.content[class_start:].index('{'))
            class_body = self.content[class_start:class_end]
            
            # Cuenta métodos (incluyendo constructores)
            method_pattern = r'(?:^\s*(?:public|private|protected|static|async)?\s*)?(\w+)\s*\([^)]*\)\s*(?::|{|=>)'
            methods = len(re.findall(method_pattern, class_body, re.MULTILINE))
            self.methods_count += methods
            self.classes_count += 1
            
            max_methods = self.config['thresholds']['max_methods_per_class']
            if methods > max_methods:
                line_no = self.content[:class_start].count('\n') + 1
                self.violations.append(Violation(
                    principle=ViolationType.SRP,
                    severity=Severity.HIGH,
                    file=self.filepath,
                    line=line_no,
                    message=f"Clase '{class_name}' tiene {methods} métodos (máximo: {max_methods})",
                    code=class_name,
                    suggestion="Divide la clase en múltiples clases especializadas"
                ))

    def _analyze_ocp(self):
        """Detecta violaciones de OCP (exceso de condicionales)"""
        function_pattern = r'(?:function\s+\w+|(?:async\s+)?(?:public|private|protected)?\s*\w+\s*\()\s*\([^)]*\)\s*(?:\{|=>)'
        
        for match in re.finditer(function_pattern, self.content):
            func_start = match.start()
            func_end = self._find_block_end(self.content, func_start + len(match.group()))
            func_body = self.content[func_start:func_end]
            
            # Cuenta if/else if
            if_count = len(re.findall(r'\b(?:if|else\s+if)\s*\(', func_body))
            max_cond = self.config['thresholds']['max_conditionals_per_method']
            
            if if_count > max_cond:
                line_no = self.content[:func_start].count('\n') + 1
                self.violations.append(Violation(
                    principle=ViolationType.OCP,
                    severity=Severity.MEDIUM,
                    file=self.filepath,
                    line=line_no,
                    message=f"Función tiene {if_count} condicionales (máximo: {max_cond})",
                    code=match.group()[:30],
                    suggestion="Refactoriza con pattern matching, switch/case o Strategy pattern"
                ))

    def _analyze_lsp(self):
        """Detecta violaciones de LSP (métodos que lanzan errores no implementados)"""
        lsp_patterns = [
            r'throw\s+new\s+Error\s*\(\s*["\'].*(?:not\s+implemented|not\s+supported)["\']',
            r'throw\s+new\s+NotImplementedError',
            r'return\s+undefined.*?\/\/\s*TODO'
        ]
        
        for pattern in lsp_patterns:
            for match in re.finditer(pattern, self.content, re.IGNORECASE):
                line_no = self.content[:match.start()].count('\n') + 1
                self.violations.append(Violation(
                    principle=ViolationType.LSP,
                    severity=Severity.HIGH,
                    file=self.filepath,
                    line=line_no,
                    message="Se detectó un método que lanza error de no implementado",
                    code=match.group()[:50],
                    suggestion="Implementa completamente el método o usa clases abstractas"
                ))

    def _analyze_isp(self):
        """Detecta violaciones de ISP (interfaces/clases abstractas muy grandes)"""
        interface_pattern = r'(?:export\s+)?(?:interface|abstract\s+class)\s+(\w+)\s*(?:\{|extends)'
        
        for match in re.finditer(interface_pattern, self.content):
            interface_name = match.group(1)
            interface_start = match.start()
            interface_end = self._find_block_end(self.content, interface_start + len(match.group()))
            interface_body = self.content[interface_start:interface_end]
            
            method_count = len(re.findall(r'(?:;|\{)', interface_body))
            
            if method_count > 6:
                line_no = self.content[:interface_start].count('\n') + 1
                self.violations.append(Violation(
                    principle=ViolationType.ISP,
                    severity=Severity.MEDIUM,
                    file=self.filepath,
                    line=line_no,
                    message=f"Interfaz/Clase abstracta '{interface_name}' define {method_count} métodos",
                    code=interface_name,
                    suggestion="Divide en interfaces más específicas (e.g., Readable, Writable)"
                ))

    def _analyze_dip(self):
        """Detecta violaciones de DIP (imports de bajo nivel)"""
        import_pattern = r'(?:import|from)\s+["\']([^"\']+)["\']|require\s*\(\s*["\']([^"\']+)["\']\s*\)'
        
        low_level_keywords = ['database', 'mongodb', 'postgresql', 'mysql', 'axios', 'fetch', 
                             'http', 'fs', 'path', 'socket', 'driver', 'orm', 'knex', 'sequelize']
        
        for match in re.finditer(import_pattern, self.content):
            module = match.group(1) or match.group(2)
            module_lower = module.lower()
            
            if any(keyword in module_lower for keyword in low_level_keywords):
                # Check if it's in a service/controller file
                if 'service' in self.filepath.lower() or 'controller' in self.filepath.lower():
                    line_no = self.content[:match.start()].count('\n') + 1
                    self.violations.append(Violation(
                        principle=ViolationType.DIP,
                        severity=Severity.MEDIUM,
                        file=self.filepath,
                        line=line_no,
                        message=f"Import de bajo nivel '{module}' en módulo de alto nivel",
                        code=module,
                        suggestion="Usa inyección de dependencias e interfaces para abstraer el módulo"
                    ))

    def _find_block_end(self, text: str, start_pos: int, open_char: str = '{', close_char: str = '}') -> int:
        """Encuentra el final de un bloque de código"""
        if start_pos >= len(text) or text[start_pos] != open_char:
            return start_pos
        
        count = 1
        pos = start_pos + 1
        in_string = False
        string_char = None
        
        while pos < len(text) and count > 0:
            char = text[pos]
            
            if char in ('"', "'", '`') and (pos == 0 or text[pos-1] != '\\'):
                if not in_string:
                    in_string = True
                    string_char = char
                elif char == string_char:
                    in_string = False
            
            if not in_string:
                if char == open_char:
                    count += 1
                elif char == close_char:
                    count -= 1
            
            pos += 1
        
        return pos

# ==========================================
# GESTOR DE REPORTES
# ==========================================

class ReportGenerator:
    """Genera reportes en diferentes formatos"""
    
    def __init__(self, results: List[AnalysisResult], config: Dict):
        self.results = results
        self.config = config
        self.timestamp = datetime.now().isoformat()

    def generate_terminal_report(self):
        """Genera un reporte para terminal con colores y formato"""
        print("\n" + "="*80)
        print(f"{'🛡️  SOLID PRINCIPLES AUDIT REPORT':^80}")
        print(f"{'Generated: '}{self.timestamp}")
        print("="*80 + "\n")
        
        total_violations = sum(len(r.violations) for r in self.results)
        total_loc = sum(r.lines_of_code for r in self.results)
        total_classes = sum(r.classes_count for r in self.results)
        
        print(f"📊 ESTADÍSTICAS GENERALES")
        print(f"   • Archivos analizados: {len(self.results)}")
        print(f"   • Total violaciones: {total_violations}")
        print(f"   • Clases detectadas: {total_classes}")
        print(f"   • Líneas de código: {total_loc}\n")
        
        # Agrupa violaciones por tipo
        violations_by_type = {}
        for result in self.results:
            for violation in result.violations:
                if violation.principle not in violations_by_type:
                    violations_by_type[violation.principle] = []
                violations_by_type[violation.principle].append(violation)
        
        for principle, violations in sorted(violations_by_type.items(), key=lambda x: x[0].value):
            print(f"\n{principle.value} ({len(violations)} violations)")
            print("-" * 80)
            for v in sorted(violations, key=lambda x: x.severity.name):
                print(f"  {v.severity.value}")
                print(f"    📄 Archivo: {v.file}:{v.line}")
                print(f"    ⚠️  Problema: {v.message}")
                print(f"    💡 Sugerencia: {v.suggestion}\n")
        
        print("="*80)
        print(f"{'END OF REPORT':^80}")
        print("="*80)

    def generate_json_report(self, output_file: str = None):
        """Genera un reporte JSON"""
        report = {
            "timestamp": self.timestamp,
            "summary": {
                "files_analyzed": len(self.results),
                "total_violations": sum(len(r.violations) for r in self.results),
                "total_classes": sum(r.classes_count for r in self.results),
                "total_methods": sum(r.methods_count for r in self.results),
                "lines_of_code": sum(r.lines_of_code for r in self.results)
            },
            "violations_by_principle": {},
            "files": []
        }
        
        for result in self.results:
            file_report = {
                "file": result.file,
                "language": result.language,
                "classes": result.classes_count,
                "methods": result.methods_count,
                "violations": [asdict(v) for v in result.violations]
            }
            report["files"].append(file_report)
            
            for v in result.violations:
                principle_name = v.principle.value
                if principle_name not in report["violations_by_principle"]:
                    report["violations_by_principle"][principle_name] = 0
                report["violations_by_principle"][principle_name] += 1
        
        json_str = json.dumps(report, indent=2, ensure_ascii=False, default=str)
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(json_str)
            print(f"✅ JSON report saved to: {output_file}")
        else:
            print(json_str)
        
        return report

    def generate_html_report(self, output_file: str = "solid_report.html"):
        """Genera un reporte HTML interactivo"""
        json_report = self.generate_json_report()
        
        html = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SOLID Audit Report</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; padding: 20px; }}
        header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 8px; margin-bottom: 30px; }}
        h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-top: 20px; }}
        .stat-box {{ background: rgba(255,255,255,0.2); padding: 15px; border-radius: 5px; text-align: center; }}
        .stat-box strong {{ font-size: 1.5em; display: block; }}
        .results {{ display: grid; gap: 20px; }}
        .violation {{ background: white; border-left: 4px solid; padding: 15px; border-radius: 5px; }}
        .violation.high {{ border-left-color: #e74c3c; }}
        .violation.medium {{ border-left-color: #f39c12; }}
        .violation.low {{ border-left-color: #3498db; }}
        .violation-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }}
        .principle {{ font-weight: bold; font-size: 1.1em; }}
        .severity {{ padding: 5px 10px; border-radius: 3px; color: white; font-size: 0.9em; }}
        .severity.high {{ background: #e74c3c; }}
        .severity.medium {{ background: #f39c12; }}
        .severity.low {{ background: #3498db; }}
        .file-link {{ color: #667eea; text-decoration: none; }}
        .suggestion {{ background: #ecf0f1; padding: 10px; border-radius: 3px; margin-top: 10px; }}
        .filters {{ margin-bottom: 20px; display: flex; gap: 10px; }}
        .filter-btn {{ padding: 8px 16px; border: 1px solid #ddd; border-radius: 5px; cursor: pointer; }}
        .filter-btn.active {{ background: #667eea; color: white; border-color: #667eea; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🛡️ SOLID Principles Audit Report</h1>
            <p>Generated: {self.timestamp}</p>
            <div class="stats">
                <div class="stat-box">
                    <strong>{json_report['summary']['files_analyzed']}</strong>
                    Files Analyzed
                </div>
                <div class="stat-box">
                    <strong>{json_report['summary']['total_violations']}</strong>
                    Violations Found
                </div>
                <div class="stat-box">
                    <strong>{json_report['summary']['total_classes']}</strong>
                    Classes
                </div>
                <div class="stat-box">
                    <strong>{json_report['summary']['lines_of_code']}</strong>
                    Lines of Code
                </div>
            </div>
        </header>
        
        <div class="results">
"""
        
        for file_report in json_report['files']:
            if file_report['violations']:
                for v in file_report['violations']:
                    severity_class = v['severity'].name.lower() if isinstance(v['severity'], dict) else 'medium'
                    html += f"""
            <div class="violation {severity_class}">
                <div class="violation-header">
                    <div>
                        <div class="principle">{v['principle']} ({v['line']})</div>
                        <div class="file-link">{v['file']}</div>
                    </div>
                    <div class="severity {severity_class}">{v['severity']}</div>
                </div>
                <p>{v['message']}</p>
                <div class="suggestion"><strong>💡 Suggestion:</strong> {v['suggestion']}</div>
            </div>
"""
        
        html += """
        </div>
    </div>
</body>
</html>
"""
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"✅ HTML report saved to: {output_file}")

# ==========================================
# ORQUESTADOR PRINCIPAL
# ==========================================

class SOLIDChecker:
    """Orquestador principal del análisis SOLID"""
    
    def __init__(self, config_file: str = None):
        self.config = self._load_config(config_file)
        self.results: List[AnalysisResult] = []

    def _load_config(self, config_file: str) -> Dict:
        """Carga la configuración desde archivo JSON"""
        if config_file and os.path.exists(config_file):
            with open(config_file, 'r') as f:
                return json.load(f)
        
        # Configuración por defecto
        return {
            "thresholds": {
                "max_methods_per_class": 10,
                "max_conditionals_per_method": 4,
                "max_parameters_per_method": 5,
                "max_class_attributes": 15,
            },
            "languages": ["py", "js", "ts", "jsx", "tsx"],
            "exclude_dirs": ["node_modules", "__pycache__", ".git", "dist", "build", "venv"],
            "exclude_files": ["test_", ".spec.", ".test."],
            "report_format": "terminal",
            "verbose": False
        }

    def analyze_project(self, directory: str = "."):
        """Analiza un directorio completo"""
        print(f"🔍 Iniciando escaneo SOLID multilenguaje...")
        print(f"📂 Directorio: {directory}")
        print(f"🎯 Lenguajes soportados: {', '.join(self.config['languages'])}\n")
        
        for root, dirs, files in os.walk(directory):
            # Filtra directorios excluidos
            dirs[:] = [d for d in dirs if d not in self.config['exclude_dirs']]
            
            for file in files:
                filepath = os.path.join(root, file)
                
                # Salta archivos de test
                if any(pattern in file for pattern in self.config['exclude_files']):
                    continue
                
                self._analyze_file(filepath)
        
        return self.results

    def _analyze_file(self, filepath: str):
        """Analiza un archivo individual"""
        _, ext = os.path.splitext(filepath)
        ext = ext.lstrip('.')
        
        if ext not in self.config['languages']:
            return
        
        if self.config['verbose']:
            print(f"   📄 Analyzing: {filepath}")
        
        try:
            if ext == "py":
                self._analyze_python(filepath)
            elif ext in ("js", "ts", "jsx", "tsx"):
                self._analyze_js_ts(filepath)
        except Exception as e:
            print(f"   ❌ Error analyzing {filepath}: {e}")

    def _analyze_python(self, filepath: str):
        """Analiza archivo Python"""
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        try:
            tree = ast.parse(content)
            analyzer = PythonSOLIDAnalyzer(filepath, self.config)
            analyzer.visit(tree)
            
            result = AnalysisResult(
                file=filepath,
                language="Python",
                violations=analyzer.violations,
                lines_of_code=len(content.split('\n')),
                classes_count=analyzer.classes_count,
                methods_count=analyzer.methods_count
            )
            self.results.append(result)
        except SyntaxError as e:
            print(f"   ⚠️  Syntax error in {filepath}: {e}")

    def _analyze_js_ts(self, filepath: str):
        """Analiza archivo JavaScript/TypeScript"""
        analyzer = JSTypeScriptAnalyzer(filepath, self.config)
        violations = analyzer.analyze()
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        result = AnalysisResult(
            file=filepath,
            language="JavaScript/TypeScript",
            violations=violations,
            lines_of_code=len(content.split('\n')),
            classes_count=analyzer.classes_count,
            methods_count=analyzer.methods_count
        )
        self.results.append(result)

# ==========================================
# INTERFAZ CLI
# ==========================================

def main():
    """Punto de entrada principal"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='🛡️ SOLID Principles Code Auditor v2.0',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python solid_checker_v2.py .                          # Analiza directorio actual
  python solid_checker_v2.py ./src --format json      # Genera reporte JSON
  python solid_checker_v2.py ./src --format html      # Genera reporte HTML
  python solid_checker_v2.py ./src --config config.json # Usa configuración personalizada
        """
    )
    
    parser.add_argument('path', nargs='?', default='.', help='Directorio o archivo a analizar')
    parser.add_argument('--config', '-c', help='Archivo de configuración JSON')
    parser.add_argument('--format', '-f', choices=['terminal', 'json', 'html'], 
                       default='terminal', help='Formato del reporte')
    parser.add_argument('--output', '-o', help='Archivo de salida (para JSON/HTML)')
    parser.add_argument('--verbose', '-v', action='store_true', help='Modo verbose')
    
    args = parser.parse_args()
    
    # Crea el checker
    checker = SOLIDChecker(config_file=args.config)
    if args.verbose:
        checker.config['verbose'] = True
    
    # Analiza
    results = checker.analyze_project(args.path)
    
    # Genera reporte
    generator = ReportGenerator(results, checker.config)
    
    if args.format == 'terminal':
        generator.generate_terminal_report()
    elif args.format == 'json':
        output_file = args.output or 'solid_report.json'
        generator.generate_json_report(output_file)
    elif args.format == 'html':
        output_file = args.output or 'solid_report.html'
        generator.generate_html_report(output_file)

if __name__ == "__main__":
    main()
