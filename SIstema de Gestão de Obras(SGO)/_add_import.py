import sys

with open(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)\gui_novo.py', 'r', encoding='utf-8') as f:
    linhas = f.readlines()

# Encontrar a linha de imports do tkinter
for i, linha in enumerate(linhas):
    if 'from tkinter import messagebox, ttk' in linha:
        linhas[i] = 'from tkinter import messagebox, ttk, simpledialog\n'
        break

with open(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)\gui_novo.py', 'w', encoding='utf-8') as f:
    f.writelines(linhas)

print("Import simpledialog adicionado")
