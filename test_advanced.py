#!/usr/bin/env python3
"""
📚 Ejemplo avanzado de violaciones SOLID para pruebas
"""

# ============== DIP VIOLATIONS ==============
# ❌ Mal: Inyectar dependencias de bajo nivel
class UserServiceBad:
    def __init__(self):
        import pymongo
        import requests
        self.db = pymongo.MongoClient("mongodb://localhost:27017")
        self.api = requests.Session()
    
    def get_user(self, user_id):
        return self.db.users.find_one({"_id": user_id})

# ✅ Bien: Usar inyección de dependencias
class UserServiceGood:
    def __init__(self, repository, http_client):
        self.repository = repository
        self.http_client = http_client
    
    def get_user(self, user_id):
        return self.repository.find_one(user_id)

# ============== ISP VIOLATIONS ==============
# ❌ Interfaz muy grande
class DataProcessor:
    """Interface demasiado gorda"""
    def read_csv(self): pass
    def read_json(self): pass
    def write_xml(self): pass
    def write_csv(self): pass
    def validate_data(self): pass
    def transform_data(self): pass
    def export_to_sql(self): pass

# ✅ Bien: Dividir en interfaces específicas
class Reader:
    def read(self): pass

class Writer:
    def write(self): pass

class Validator:
    def validate(self): pass

# ============== SRP + OCP VIOLATIONS ==============
# ❌ Mal: Clase que hace todo + Condicionales excesivos
class OrderProcessor:
    def create_order(self, items, user): pass
    def calculate_price(self, items): pass
    def apply_discount(self, price, code): pass
    def validate_payment(self, card): pass
    def charge_card(self, amount): pass
    def update_inventory(self, items): pass
    def send_confirmation_email(self, user): pass
    def log_order(self, order_id): pass
    def generate_invoice_pdf(self, order): pass
    def track_shipment(self, order_id): pass
    def handle_returns(self, order_id): pass
    def process_refund(self, order_id): pass
    
    def calculate_tax(self, state, amount):
        if state == "CA":
            return amount * 0.0725
        elif state == "TX":
            return amount * 0.0625
        elif state == "NY":
            return amount * 0.04
        elif state == "FL":
            return amount * 0.06
        elif state == "PA":
            return amount * 0.06
        else:
            return amount * 0.05

# ✅ Bien: Separated responsibilities + Strategy pattern
class TaxStrategy:
    def calculate(self, amount): pass

class CaliforniaTaxStrategy(TaxStrategy):
    def calculate(self, amount):
        return amount * 0.0725

class PaymentProcessor:
    def process(self, amount): pass

class EmailNotifier:
    def notify(self, user, message): pass

class InventoryManager:
    def update(self, items): pass

# ============== LSP VIOLATIONS ==============
# ❌ Mal: Romper contrato de clase padre
class Shape:
    def area(self): pass

class Rectangle(Shape):
    def __init__(self, width, height):
        self.width = width
        self.height = height
    
    def area(self):
        return self.width * self.height

class Circle(Shape):
    def __init__(self, radius):
        self.radius = radius
    
    def area(self):
        raise NotImplementedError("Circle area calculation not yet implemented")

# ✅ Bien: Implementar el contrato correctamente
import math

class CircleGood(Shape):
    def __init__(self, radius):
        self.radius = radius
    
    def area(self):
        return math.pi * self.radius ** 2

# ============== IMPROVED CLASSES ==============

class UserRepository:
    """Abstrae la lógica de base de datos"""
    def find_one(self, user_id): pass
    def find_all(self): pass
    def save(self, user): pass

class HTTPClient:
    """Abstrae las llamadas HTTP"""
    def get(self, url): pass
    def post(self, url, data): pass

class NotificationService:
    def __init__(self, email_sender):
        self.email_sender = email_sender
    
    def notify_user(self, user, message):
        self.email_sender.send(user.email, message)

class PaymentService:
    def __init__(self, payment_gateway):
        self.payment_gateway = payment_gateway
    
    def process_payment(self, amount, card):
        return self.payment_gateway.charge(amount, card)
