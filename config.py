import os 
from dotenv import load_dotenv

load_dotenv()

PG_HOST = os.environ.get("PG_HOST") 
PG_USER = os.environ.get("PG_USER") 
PG_PASSWORD = os.environ.get("PG_PASSWORD") 
PG_PORT = os.environ.get("PG_PORT")
PG_DBNAME = os.environ.get("PG_DBNAME")
CSV_PATH = os.environ.get("CSV_PATH")