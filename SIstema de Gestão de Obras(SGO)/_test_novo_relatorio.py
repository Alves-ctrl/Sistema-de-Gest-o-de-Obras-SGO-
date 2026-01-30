import sys
sys.path.append(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)')

from sistema.servicos import relatorios, cadastros

# Carregar dados
obras = cadastros.listar_obras()
print(f"Obras: {len(obras)}")
if obras:
    print(f"Primeira obra: {obras[0]['nome']}")

# Testar a função com novo parâmetro
try:
    dados, resumo = relatorios.gerar_relatorio_customizado(
        'Marina', 
        '01/01/2026', 
        '31/12/2026', 
        'Infra+Supra', 
        'todos'
    )
    print(f"✓ Dados retornados: {len(dados)} produtos")
    print(f"Resumo: {resumo}")
    if dados:
        print(f"Primeiro produto: {dados[0]}")
except Exception as e:
    print(f"✗ Erro: {e}")
    import traceback
    traceback.print_exc()
