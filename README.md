# 🛡️ SOLID Principles Code Auditor

Un analizador estático de código en Python diseñado para escanear tu backend en busca de **olores de código (code smells)** que sugieran posibles violaciones a los principios **SOLID**.

Utiliza el módulo nativo `ast` (Abstract Syntax Tree) de Python para desglosar la estructura de tus archivos fuente sin ejecutar el código, garantizando un escaneo seguro, rápido y ligero.

---

## 🚀 ¿Qué principios detecta?

Debido a que SOLID se centra en el diseño arquitectónico, una automatización completa es imposible, pero este script actúa como un primer filtro automatizado buscando patrones críticos:

*   **S - Single Responsibility Principle (Responsabilidad Única):** Detecta clases con más de 10 métodos, sugiriendo que la clase podría estar asumiendo demasiadas responsabilidades.
*   **O - Open/Closed Principle (Abierto/Cerrado):** Identifica métodos con un uso excesivo de condicionales anidados o múltiples (`if`/`elif`), indicando que se debería extender el comportamiento mediante polimorfismo o patrones de diseño en lugar de modificar la función.
*   **L - Liskov Substitution Principle (Sustitución de Liskov):** Alerta sobre métodos que lanzan explícitamente `NotImplementedError`, lo cual suele romper el contrato de la clase padre y violar la confianza del cliente en la jerarquía.

---

## 🛠️ Requisitos e Instalación

El script está construido utilizando la librería estándar de Python, por lo que **no requiere ninguna dependencia externa**.

1. Descarga o copia el archivo `solid_checker.py`.
2. Colócalo en la raíz de tu proyecto o en cualquier ubicación accesible por tu terminal.
3. Asegúrate de tener instalado Python 3.x:
   ```bash
   python --version
   ```

---

## 💻 Modo de Uso

Puedes ejecutar el auditor apuntando a cualquier directorio o archivo. Por defecto, si no especificas una ruta, escaneará el directorio actual.

### Escanear el directorio actual
```bash
python solid_checker.py
```

### Escanear un directorio específico (ej. tu backend)
```bash
python solid_checker.py ./src/backend
```

### Ejemplo de Salida en Terminal
```text
Iniciando escaneo SOLID en: ./src/backend
==================================================
[SRP Alerta] Clase 'UserManager' en ./src/backend/services.py tiene demasiados métodos (14). ¿Está haciendo más de una sola cosa?
[OCP Alerta] Método 'calculate_tax' en la clase 'PaymentProcessor' tiene mucha lógica condicional (6 'if'). Considera usar polimorfismo o patrones de diseño.
[LSP Alerta] Método 'delete' en 'ReadOnlyRepository' lanza 'NotImplementedError'. Si esta clase hereda de otra, podría estar violando LSP al romper el contrato.
==================================================
Escaneo finalizado.
```

---

## 📋 Guía Manual para el resto de Principios

Los principios **ISP** y **DIP** requieren de una inspección humana o de herramientas de tipado estático más complejas. Usa esta lista de verificación en tu revisión de código:

### **I** - Interface Segregation (Segregación de Interfaces)
*   **El problema:** Clases que implementan interfaces o heredan de clases abstractas que las obligan a implementar métodos que no necesitan o que dejan vacíos.
*   **Qué buscar:** Revisa si tus interfaces tienen demasiadas firmas de métodos. Si es así, divídelas en interfaces más pequeñas y orientadas a propósitos específicos.

### **D** - Dependency Inversion (Inversión de Dependencias)
*   **El problema:** Módulos de alto nivel (como tu lógica de negocio) importando directamente módulos de bajo nivel (como el cliente de base de datos ORM o un SDK de terceros).
*   **Qué buscar:** Busca declaraciones `import` de infraestructura dentro de tus servicios.
*   **Solución:** Usa **Inyección de Dependencias**. Pasa las conexiones de base de datos o clientes de API como parámetros en el constructor (inicializador) de tus clases usando abstracciones.

---

## ⚙️ Personalización del Script

Puedes ajustar la sensibilidad del script modificando las variables dentro de `solid_checker.py`:

*   **Para el SRP:** Cambia `if num_methods > 10:` por el número máximo de métodos que consideres saludable para una clase en tu equipo.
*   **Para el OCP:** Cambia `if ifs_count > 4:` para aumentar o reducir la tolerancia a bloques condicionales antes de que salte la alerta.

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Siéntete libre de modificarlo, extenderlo y adaptarlo a las necesidades de tu equipo.
