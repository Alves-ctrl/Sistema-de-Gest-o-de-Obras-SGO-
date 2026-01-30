import sys
sys.path.append(r'c:\Users\Gb_alves\Desktop\SIstema de Gestão de Obras(SGO)')

from sistema.servicos import relatorios, cadastros

print("=" * 50)
print("VERIFICANDO DADOS DO BANCO")
print("=" * 50)

# Verificar lançamentos
lancamentos = relatorios.listar_lancamentos()
print(f"\n✓ Lançamentos encontrados: {len(lancamentos)}")
if lancamentos:
    print(f"Primeiro lançamento: {lancamentos[0]}")
    familias = set(l['familia'] for l in lancamentos)
    print(f"Famílias encontradas: {sorted(list(familias))}")
else:
    print("⚠ NENHUM lançamento encontrado!")

# Verificar produtos
produtos = cadastros.listar_produtos()
print(f"\n✓ Produtos encontrados: {len(produtos)}")
if produtos:
    print(f"Primeiros 3 produtos:")
    for p in produtos[:3]:
        print(f"  - {p}")
else:
    print("⚠ NENHUM produto encontrado!")

# Verificar obras
obras = cadastros.listar_obras()
print(f"\n✓ Obras encontradas: {len(obras)}")
if obras:
    print(f"Primeiras 3 obras:")
    for o in obras[:3]:
        print(f"  - {o}")
else:
    print("⚠ NENHUMA obra encontrada!")
