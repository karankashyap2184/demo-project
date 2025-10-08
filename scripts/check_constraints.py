import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

try:
    # Connect to the database
    conn = psycopg2.connect(
        dbname="fastapi",
        user="postgres",
        password="karanm8n",
        host="localhost",
        port="5432"
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)

    # Create a cursor
    cur = conn.cursor()

    # Query to get foreign key constraints
    cur.execute("""
        SELECT conname, conrelid::regclass, a.attname as colname, 
               confrelid::regclass as referenced_table,
               af.attname as referenced_col
        FROM pg_constraint c
        JOIN pg_attribute a ON a.attnum = ANY(c.conkey) AND a.attrelid = c.conrelid
        JOIN pg_attribute af ON af.attnum = ANY(c.confkey) AND af.attrelid = c.confrelid
        WHERE c.contype='f' AND c.conrelid='posts'::regclass;
    """)
    
    constraints = cur.fetchall()
    print("\nForeign Key Constraints on 'posts' table:")
    for constraint in constraints:
        print(f"Constraint Name: {constraint[0]}")
        print(f"From Table: {constraint[1]}")
        print(f"Column: {constraint[2]}")
        print(f"References Table: {constraint[3]}")
        print(f"References Column: {constraint[4]}")
        print("-" * 50)

except Exception as e:
    print(f"Error: {e}")

finally:
    if 'cur' in locals():
        cur.close()
    if 'conn' in locals():
        conn.close()