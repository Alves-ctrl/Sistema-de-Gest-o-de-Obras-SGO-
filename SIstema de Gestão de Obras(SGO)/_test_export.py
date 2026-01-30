import sys
sys.path.append(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)')

from sistema.servicos import relatorios

# Testar relatório
dados, resumo = relatorios.gerar_relatorio_customizado(
    'Marina', 
    '01/01/2026', 
    '31/12/2026', 
    'Infra+Supra', 
    'todos'
)

print(f"Dados para exportar: {len(dados)} produtos")
print(f"Resumo: {resumo}")

# Testar exportação
try:
    resultado = relatorios.exportar_relatorio_excel('_teste_relatorio', dados, resumo)
    if resultado:
        print("✓ Arquivo exportado com sucesso!")
    else:
        print("✗ Erro ao exportar")
except Exception as e:
    print(f"✗ Erro: {e}")
    import traceback
    traceback.print_exc()
