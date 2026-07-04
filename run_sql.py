import sqlite3
import re

def run():
    with open('query.sql', 'r') as f:
        sql = f.read()
    
    # SQLite does not support ILIKE, we replace it with LIKE which is case-insensitive by default in SQLite
    sql = re.sub(r'\bILIKE\b', 'LIKE', sql, flags=re.IGNORECASE)
    
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    # Split queries by semicolon to execute them one by one
    queries = sql.split(';')
    
    for q in queries:
        q = q.strip()
        if not q:
            continue
            
        try:
            cursor.execute(q)
            # Fetch results if it's a SELECT query
            if cursor.description:
                cols = [desc[0] for desc in cursor.description]
                rows = cursor.fetchall()
                
                # Check for comments to print as header
                lines = q.split('\n')
                for line in lines:
                    if line.strip().startswith('--'):
                        print(f"\n{line.strip()}")
                
                # Manual formatting of the table
                col_widths = [len(str(c)) for c in cols]
                for row in rows:
                    for i, val in enumerate(row):
                        col_widths[i] = max(col_widths[i], len(str(val)))
                
                header = " | ".join(str(c).ljust(w) for c, w in zip(cols, col_widths))
                print("-" * len(header))
                print(header)
                print("-" * len(header))
                for row in rows:
                    print(" | ".join(str(v).ljust(w) for v, w in zip(row, col_widths)))
                print()
            else:
                conn.commit()
        except Exception as e:
            print(f"Error executing query: {e}\nQuery: {q}")

if __name__ == '__main__':
    run()
