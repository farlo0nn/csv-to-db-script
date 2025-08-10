import psycopg2
import csv
from dataclasses import dataclass
from config import *

@dataclass
class Theme:
    id: int
    value: str

@dataclass
class Casino:
    id: int
    name: str
    theme_id: int

def get_db_connection():
    return psycopg2.connect(
        host=PG_HOST,
        user=PG_USER,
        password=PG_PASSWORD,
        port=PG_PORT,
        dbname=PG_DBNAME
    )

def create_tables(cur):
    cur.execute("""
        CREATE TABLE IF NOT EXISTS themes (
            id SERIAL PRIMARY KEY,
            value VARCHAR(255) UNIQUE NOT NULL
        )
    """)
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS casinos (
            id INTEGER PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            theme_id INTEGER REFERENCES themes(id)
        )
    """)

def insert_theme(cur, theme_value):

    if not theme_value or theme_value.strip() == '':
        return None
    
    cur.execute("""
        INSERT INTO themes (value) VALUES (%s) 
        ON CONFLICT (value) DO NOTHING
        RETURNING id
    """, (theme_value.strip(),))
    
    result = cur.fetchone()
    if result:
        return result[0]
    else:
        # Get existing ID
        cur.execute("SELECT id FROM themes WHERE value = %s", (theme_value.strip(),))
        return cur.fetchone()[0]

def insert_casino(cur, casino_id, casino_name, theme_id):
    cur.execute("""
        INSERT INTO casinos (id, name, theme_id) VALUES (%s, %s, %s)
        ON CONFLICT (id) DO UPDATE SET 
            name = EXCLUDED.name,
            theme_id = EXCLUDED.theme_id
    """, (casino_id, casino_name, theme_id))

def main():
    connection = None
    try:
        connection = get_db_connection()
        cur = connection.cursor()
        
        create_tables(cur)

        with open(CSV_PATH, 'r', encoding='utf-8') as csv_file:
            csv_reader = csv.reader(csv_file)
 
            header = next(csv_reader, None)
            print(header)

            processed_count = 0 
            for row in csv_reader:
                
                prod_id = row[0]
                prod_name = row[1]
                prod_theme = row[2] if len(row) > 2 else ""

                try:
                    theme_id = insert_theme(cur, prod_theme)
                    casino = insert_casino(cur, prod_id, prod_name, theme_id)
                    processed_count += 1
                    print(f"Processed: ID={prod_id}, Name={prod_name}, Theme={prod_theme}")
                except (ValueError):
                    print("Error occurred")

        connection.commit()
        print(f"Successfully processed {processed_count} records")

        cur.execute("SELECT COUNT(*) FROM themes")
        theme_count = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM casinos")
        casino_count = cur.fetchone()[0]
        
        print(f"Total themes in database: {theme_count}")
        print(f"Total casinos in database: {casino_count}")
        
    except psycopg2.Error as e:
        print(f"Database error: {e}")
        if connection:
            connection.rollback()
    except FileNotFoundError:
        print(f"CSV file not found: {CSV_PATH}")
    except Exception as e:
        print(f"Unexpected error: {e}")
        if connection:
            connection.rollback()
    finally:
        if connection:
            connection.close()

if __name__ == "__main__":
    main()