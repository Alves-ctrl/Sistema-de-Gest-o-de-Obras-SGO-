import os
import shutil

BASE_DIR = os.path.dirname(__file__)
BACKUP_DIR = os.path.join(BASE_DIR, "backup")
DADOS_DIR = os.path.join(BASE_DIR, "dados")

if os.path.exists(BACKUP_DIR):
    shutil.rmtree(DADOS_DIR)
    shutil.copytree(BACKUP_DIR, DADOS_DIR)
    print("Dados revertidos para CSV. Remova gestao_obras.db se quiser voltar ao SQLite.")
else:
    print("Pasta backup não encontrada.")