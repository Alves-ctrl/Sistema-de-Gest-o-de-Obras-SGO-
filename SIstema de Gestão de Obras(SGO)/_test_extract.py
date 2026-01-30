import sys
sys.path.append(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)')

from sistema.servicos import relatorios, cadastros

# Simular o que a função faz
lancamentos = relatorios.listar_lancamentos()
print(f"Lançamentos: {len(lancamentos)}")

familias_set = set(l['familia'] for l in lancamentos)
familias_list = sorted(list(familias_set))
print(f"Famílias extraídas: {familias_list}")

produtos_list = cadastros.listar_produtos()
print(f"Produtos extraídos: {len(produtos_list)}")

# Testar se a variável está preenchida
if familias_list:
    print("✓ Famílias: OK")
else:
    print("✗ Famílias: VAZIA")

if produtos_list:
    print("✓ Produtos: OK")
else:
    print("✗ Produtos: VAZIA")
