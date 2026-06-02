# test_back.py

# ---------------------------------------------------------
# 1. VIOLACIÓN DE SRP (Single Responsibility Principle)
# Tu script alertará porque esta clase supera los 10 métodos.
# Además, mezcla lógica de usuario, autenticación, logs y BD.
# ---------------------------------------------------------
class UserSystemManager:
    def __init__(self, user_id):
        self.user_id = user_id

    def get_user_data(self): pass
    def update_profile(self): pass
    def change_password(self): pass
    def validate_email(self): pass
    def login_user(self): pass
    def logout_user(self): pass
    def log_session_activity(self): pass
    def send_welcome_email(self): pass
    def connect_to_database(self): pass
    def execute_query(self): pass
    def backup_user_table(self): pass  # Método número 11 (Disparará la alerta)
    def generate_pdf_report(self): pass


# ---------------------------------------------------------
# 2. VIOLACIÓN DE OCP (Open/Closed Principle)
# Tu script alertará porque el método tiene más de 4 bloques 'if'
# obligando a modificar la clase cada vez que se agrega un rol.
# ---------------------------------------------------------
class PermissionChecker:
    def check_access_by_role(self, role):
        # Cuenta con 5 estructuras condicionales (Disparará la alerta)
        if role == "admin":
            return "Acceso total a todo el sistema"
        elif role == "editor":
            return "Acceso a modificar contenido"
        elif role == "moderador":
            return "Acceso a revisar comentarios"
        elif role == "usuario":
            return "Acceso a ver su propio perfil"
        else:
            return "Acceso denegado"


# ---------------------------------------------------------
# 3. VIOLACIÓN DE LSP (Liskov Substitution Principle)
# Una clase hija rompe el comportamiento esperado lanzando 
# una excepción en lugar de cumplir el contrato de la clase padre.
# ---------------------------------------------------------
class BaseRepository:
    def save(self, data):
        print("Guardando datos en el almacenamiento...")

    def delete(self, record_id):
        print(f"Eliminando registro {record_id}...")

class ReadOnlyUserRepository(BaseRepository):
    def save(self, data):
        # Rompe el principio al no permitir la funcionalidad heredada
        # Tu script buscará el 'NotImplementedError' dentro de una clase (Disparará la alerta)
        raise NotImplementedError("Esta base de datos es de solo lectura. No puedes guardar.")