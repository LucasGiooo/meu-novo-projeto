import pyodbc
import os

conn_str = 'DRIVER={ODBC Driver 18 for SQL Server};SERVER=WIN-POMSLITR8DN\\SQLEXPRESS;DATABASE=atelie;UID=sa;PWD=Gio190199;TrustServerCertificate=yes;'

def create_tables():
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    
    # Table: clients
    print("Creating table: clients...")
    cursor.execute('''
        IF OBJECT_ID('clients', 'U') IS NULL
        BEGIN
            CREATE TABLE clients (
                id INT PRIMARY KEY IDENTITY(1,1),
                name NVARCHAR(255) NOT NULL,
                phone NVARCHAR(50),
                address NVARCHAR(MAX),
                birthday DATE,
                created_at DATETIME DEFAULT GETDATE()
            )
        END
    ''')

    # Table: services
    print("Creating table: services...")
    cursor.execute('''
        IF OBJECT_ID('services', 'U') IS NULL
        BEGIN
            CREATE TABLE services (
                id INT PRIMARY KEY IDENTITY(1,1),
                client_id INT NOT NULL,
                description NVARCHAR(MAX) NOT NULL,
                status NVARCHAR(50) DEFAULT 'Pendente',
                start_date DATE,
                deadline_date DATE,
                price DECIMAL(10,2),
                created_at DATETIME DEFAULT GETDATE(),
                FOREIGN KEY (client_id) REFERENCES clients (id) ON DELETE CASCADE
            )
        END
    ''')

    # Table: payments
    print("Creating table: payments...")
    cursor.execute('''
        IF OBJECT_ID('payments', 'U') IS NULL
        BEGIN
            CREATE TABLE payments (
                id INT PRIMARY KEY IDENTITY(1,1),
                service_id INT NOT NULL,
                amount DECIMAL(10,2) NOT NULL,
                date DATE DEFAULT CAST(GETDATE() AS DATE),
                type NVARCHAR(50),
                notes NVARCHAR(MAX),
                created_at DATETIME DEFAULT GETDATE(),
                FOREIGN KEY (service_id) REFERENCES services (id) ON DELETE CASCADE
            )
        END
    ''')

    # Table: users
    print("Creating table: users...")
    cursor.execute('''
        IF OBJECT_ID('users', 'U') IS NULL
        BEGIN
            CREATE TABLE users (
                id INT PRIMARY KEY IDENTITY(1,1),
                username NVARCHAR(255) UNIQUE NOT NULL,
                password_hash NVARCHAR(255) NOT NULL,
                created_at DATETIME DEFAULT GETDATE()
            )
        END
    ''')

    # Table: settings
    print("Creating table: settings...")
    cursor.execute('''
        IF OBJECT_ID('settings', 'U') IS NULL
        BEGIN
            CREATE TABLE settings (
                id INT PRIMARY KEY IDENTITY(1,1),
                user_id INT NOT NULL,
                app_name NVARCHAR(255) DEFAULT 'Ateliê Pro',
                logo_url NVARCHAR(MAX),
                primary_color NVARCHAR(50) DEFAULT '#4f46e5',
                secondary_color NVARCHAR(50) DEFAULT '#ec4899',
                updated_at DATETIME DEFAULT GETDATE(),
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        END
    ''')
    
    conn.commit()
    conn.close()
    print("Database schema initialized successfully.")

if __name__ == "__main__":
    create_tables()
