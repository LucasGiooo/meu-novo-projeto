import http.server
import socketserver
import json
import pyodbc 
import os
import re
import hashlib
import secrets

import sys
from datetime import date, datetime
from decimal import Decimal

PORT = 5000

if getattr(sys, 'frozen', False):
    STATIC_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    STATIC_DIR = BASE_DIR

CLIENT_URL = "http://localhost:5500" 
DB_CONN_STR = 'DRIVER={ODBC Driver 18 for SQL Server};SERVER=WIN-POMSLITR8DN\\SQLEXPRESS;DATABASE=atelie;UID=sa;PWD=Gio190199;TrustServerCertificate=yes;'

def get_db_connection():
    conn = pyodbc.connect(DB_CONN_STR)
    return conn

def dict_fetchall(cursor):
    columns = [column[0] for column in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]

def dict_fetchone(cursor):
    row = cursor.fetchone()
    if row is None:
        return None
    columns = [column[0] for column in cursor.description]
    return dict(zip(columns, row))

class CustomJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (date, datetime)):
            return obj.isoformat()
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

class RequestHandler(http.server.BaseHTTPRequestHandler):
    def _set_headers(self, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*') 
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-User-ID')
        self.end_headers()

    def do_OPTIONS(self):
        self._set_headers()

    def serve_file(self, filename, content_type):
        try:
            path = os.path.join(STATIC_DIR, filename)
            with open(path, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-type', content_type)
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "File not found"}).encode())

    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.serve_file('index.html', 'text/html')
            return
        elif self.path == '/styles.css':
            self.serve_file('styles.css', 'text/css')
            return
        elif self.path == '/script.js':
            self.serve_file('script.js', 'application/javascript')
            return

        if self.path == '/clients':
            self.handle_get_clients()
        elif self.path == '/services':
            self.handle_get_services()
        elif self.path == '/payments':
            self.handle_get_payments()
        elif self.path.startswith('/settings'):
            self.handle_get_settings()
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Not Found"}).encode())

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        if content_length > 0:
            data = json.loads(post_data)
        else:
            data = {}

        if self.path == '/clients':
            self.handle_create_client(data)
        elif self.path == '/services':
            self.handle_create_service(data)
        elif self.path == '/payments':
            self.handle_create_payment(data)
        elif self.path == '/register':
            self.handle_register(data)
        elif self.path == '/login':
            self.handle_login(data)
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Not Found"}).encode())

    def do_PUT(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        if content_length > 0:
            data = json.loads(post_data)
        else:
            data = {}

        match_client = re.match(r'^/clients/(\d+)$', self.path)
        if match_client:
            client_id = int(match_client.group(1))
            self.handle_update_client(client_id, data)
            return

        match_service = re.match(r'^/services/(\d+)$', self.path)
        if match_service:
            service_id = int(match_service.group(1))
            if self.path.endswith('/status'):
                 self.handle_update_service_status(service_id, data)
            else:
                 self.handle_update_service(service_id, data)
            return

        if self.path == '/settings':
            self.handle_update_settings(data)
            return

        self._set_headers(404)
        self.wfile.write(json.dumps({"error": "Not Found"}).encode())

    def do_DELETE(self):
        match_client = re.match(r'^/clients/(\d+)$', self.path)
        if match_client:
            client_id = int(match_client.group(1))
            self.handle_delete_client(client_id)
            return

        match_service = re.match(r'^/services/(\d+)$', self.path)
        if match_service:
            service_id = int(match_service.group(1))
            self.handle_delete_service(service_id)
            return

        self._set_headers(404)
        self.wfile.write(json.dumps({"error": "Not Found"}).encode())

    # --- HANDLERS ---

    def handle_get_clients(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM clients')
        clients = dict_fetchall(cursor)
        conn.close()
        self._set_headers()
        self.wfile.write(json.dumps(clients, cls=CustomJSONEncoder).encode())

    def handle_create_client(self, data):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO clients (name, phone, address, birthday)
            OUTPUT INSERTED.id
            VALUES (?, ?, ?, ?)
        ''', (data.get('name'), data.get('phone'), data.get('address'), data.get('birthday')))
        new_id = cursor.fetchone()[0]
        conn.commit()
        conn.close()
        self._set_headers(201)
        self.wfile.write(json.dumps({"id": new_id, "message": "Client created successfully"}).encode())

    def handle_update_client(self, client_id, data):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE clients SET name=?, phone=?, address=?, birthday=?
            WHERE id=?
        ''', (data.get('name'), data.get('phone'), data.get('address'), data.get('birthday'), client_id))
        conn.commit()
        conn.close()
        self._set_headers(200)
        self.wfile.write(json.dumps({"message": "Client updated successfully"}).encode())

    def handle_delete_client(self, client_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM clients WHERE id=?', (client_id,))
        conn.commit()
        conn.close()
        self._set_headers(200)
        self.wfile.write(json.dumps({"message": "Client deleted successfully"}).encode())

    def handle_get_services(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*, c.name as client_name 
            FROM services s 
            JOIN clients c ON s.client_id = c.id
        ''')
        services = dict_fetchall(cursor)
        conn.close()
        self._set_headers()
        self.wfile.write(json.dumps(services, cls=CustomJSONEncoder).encode())

    def handle_create_service(self, data):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO services (client_id, description, status, start_date, deadline_date, price)
            OUTPUT INSERTED.id
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (data['client_id'], data['description'], data.get('status', 'Pendente'), 
              data.get('start_date'), data.get('deadline_date'), data['price']))
        new_id = cursor.fetchone()[0]
        conn.commit()
        conn.close()
        self._set_headers(201)
        self.wfile.write(json.dumps({"id": new_id, "message": "Service created successfully"}).encode())

    def handle_update_service(self, service_id, data):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE services SET client_id=?, description=?, status=?, start_date=?, deadline_date=?, price=?
            WHERE id=?
        ''', (data.get('client_id'), data.get('description'), data.get('status'), 
              data.get('start_date'), data.get('deadline_date'), data.get('price'), service_id))
        conn.commit()
        conn.close()
        self._set_headers(200)
        self.wfile.write(json.dumps({"message": "Service updated successfully"}).encode())

    def handle_delete_service(self, service_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM services WHERE id=?', (service_id,))
        conn.commit()
        conn.close()
        self._set_headers(200)
        self.wfile.write(json.dumps({"message": "Service deleted successfully"}).encode())

    def handle_update_service_status(self, id, data):
        status = data.get('status')
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE services SET status = ? WHERE id = ?', (status, id))
        conn.commit()
        conn.close()
        self._set_headers()
        self.wfile.write(json.dumps({"message": "Service status updated"}).encode())

    def handle_get_payments(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.*, s.description as service_description, c.name as client_name
            FROM payments p
            JOIN services s ON p.service_id = s.id
            JOIN clients c ON s.client_id = c.id
        ''')
        payments = dict_fetchall(cursor)
        conn.close()
        self._set_headers()
        self.wfile.write(json.dumps(payments, cls=CustomJSONEncoder).encode())

    def handle_create_payment(self, data):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO payments (service_id, amount, date, type, notes)
            OUTPUT INSERTED.id
            VALUES (?, ?, ?, ?, ?)
        ''', (data['service_id'], data['amount'], data.get('date'), data.get('type'), data.get('notes')))
        new_id = cursor.fetchone()[0]
        conn.commit()
        conn.close()
        self._set_headers(201)
        self.wfile.write(json.dumps({"id": new_id, "message": "Payment recorded successfully"}).encode())

    # --- AUTH & SETTINGS HANDLERS ---

    def handle_register(self, data):
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            self._set_headers(400)
            self.wfile.write(json.dumps({"error": "Username and password required"}).encode())
            return

        password_hash = hashlib.sha256(password.encode()).hexdigest()

        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('INSERT INTO users (username, password_hash) OUTPUT INSERTED.id VALUES (?, ?)', (username, password_hash))
            user_id = cursor.fetchone()[0]
            
            cursor.execute('INSERT INTO settings (user_id) VALUES (?)', (user_id,))
            
            conn.commit()
            conn.close()
            
            self._set_headers(201)
            self.wfile.write(json.dumps({"message": "User registered successfully"}).encode())
        except pyodbc.IntegrityError:
            self._set_headers(409)
            self.wfile.write(json.dumps({"error": "Username already exists"}).encode())

    def handle_login(self, data):
        username = data.get('username')
        password = data.get('password')
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ? AND password_hash = ?', (username, password_hash))
        user = dict_fetchone(cursor)
        conn.close()

        if user:
            self._set_headers(200)
            self.wfile.write(json.dumps({"message": "Login successful", "user_id": user['id'], "username": user['username']}, cls=CustomJSONEncoder).encode())
        else:
            self._set_headers(401)
            self.wfile.write(json.dumps({"error": "Invalid credentials"}).encode())

    def handle_get_settings(self):
        user_id = self.headers.get('X-User-ID')
        if not user_id:
            self._set_headers(401)
            self.wfile.write(json.dumps({"error": "Unauthorized"}).encode())
            return

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM settings WHERE user_id = ?', (user_id,))
        settings = dict_fetchone(cursor)
        conn.close()

        if settings:
            self._set_headers(200)
            self.wfile.write(json.dumps(settings, cls=CustomJSONEncoder).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Settings not found"}).encode())

    def handle_update_settings(self, data):
        user_id = self.headers.get('X-User-ID')
        if not user_id:
            self._set_headers(401)
            self.wfile.write(json.dumps({"error": "Unauthorized"}).encode())
            return

        app_name = data.get('app_name')
        primary_color = data.get('primary_color')
        secondary_color = data.get('secondary_color')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE settings 
            SET app_name = ?, primary_color = ?, secondary_color = ?, updated_at = GETDATE()
            WHERE user_id = ?
        ''', (app_name, primary_color, secondary_color, user_id))
        conn.commit()
        conn.close()

        self._set_headers(200)
        self.wfile.write(json.dumps({"message": "Settings updated"}).encode())


def run():
    print(f"Serving Atelier API (pyodbc) at port {PORT}")
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(("", PORT), RequestHandler) as httpd:
        httpd.serve_forever()

if __name__ == "__main__":
    run()
