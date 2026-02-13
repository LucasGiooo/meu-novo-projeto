import sqlite3
import os
import sys
from prettytable import PrettyTable

DB_NAME = "atelie.sqlite"
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), DB_NAME)

def query_db(query):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(query)
        
        if query.strip().upper().startswith("SELECT"):
            rows = cursor.fetchall()
            if rows:
                table = PrettyTable()
                table.field_names = [description[0] for description in cursor.description]
                for row in rows:
                    table.add_row(row)
                print(table)
            else:
                print("No results found.")
        else:
            conn.commit()
            print(f"Query executed successfully. Rows affected: {cursor.rowcount}")
            
        conn.close()
    except sqlite3.Error as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    # Check if prettytable is installed, if not, offer basic output or warn
    try:
        import prettytable
    except ImportError:
        print("Tip: Install 'prettytable' for better output: pip install prettytable")
        print(" Proceeding with basic output...")
        # Define mock PrettyTable if missing
        class PrettyTable:
            def __init__(self): self.rows = []; self.field_names = []
            def add_row(self, row): self.rows.append(row)
            def __str__(self): return str(self.field_names) + "\n" + "\n".join([str(r) for r in self.rows])

    print(f"--- Database Query Tool ({DB_NAME}) ---")
    if len(sys.argv) > 1:
        # Execute query from arguments
        sql = " ".join(sys.argv[1:])
        query_db(sql)
    else:
        # Interactive mode
        print("Enter your SQL query (or 'exit' to quit):")
        while True:
            try:
                sql = input("> ")
                if sql.lower() in ('exit', 'quit'):
                    break
                if not sql.strip():
                    continue
                query_db(sql)
            except KeyboardInterrupt:
                print("\nExiting...")
                break
