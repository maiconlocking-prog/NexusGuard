import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))
DATABASE_PATH = os.getenv("DATABASE_PATH", "database/nexusguard.db")

# Configurações padrão
DEFAULT_WARN_LIMIT = 3
DEFAULT_MUTE_TIME = 3600  # 1 hora em segundos
ANTI_FLOOD_LIMIT = 5      # mensagens
ANTI_FLOOD_TIME = 8       # segundos
