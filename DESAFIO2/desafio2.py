"""StockPy - Tema 3, etapas 1 e 2. Execute com Python 3.10 ou superior.

Os dados ficam em memória e são apagados ao encerrar o programa.
Cada venda guarda o preço praticado, preservando o histórico após alterações.
"""

from decimal import Decimal, InvalidOperation

PERIODOS = ("Manhã", "Tarde", "Noite", "Madrugada")


def dinheiro(valor):
    """Formata um valor monetário com duas casas decimais."""
    return "R$ " + format(valor, ".2f").replace(".", ",")


def ler_texto(mensagem):
    while True:
        texto = input(mensagem).strip()
        if texto:
            return texto
        print("O campo não pode ficar vazio.")


def ler_inteiro(mensagem, minimo=0, maximo=None):
    while True:
        try:
            valor = int(input(mensagem))
            if valor >= minimo and (maximo is None or valor <= maximo):
                return valor
        except ValueError:
            pass
        limite = f" até {maximo}" if maximo is not None else " ou maior"
        print(f"Informe um número inteiro de {minimo}{limite}.")


def ler_preco(mensagem):
    while True:
        try:
            valor = Decimal(input(mensagem).strip().replace(",", "."))
            if valor.is_finite() and valor > 0:
                return valor
        except InvalidOperation:
            pass
        print("Informe um preço numérico maior que zero.")


def buscar_produto(produtos, codigo):
    """Retorna o produto com o código informado, ou None."""
    for produto in produtos:
        if produto["codigo"] == codigo:
            return produto
    return None


def buscar_produto_recursivo(produtos, codigo, indice=0):
    """Busca um produto por chamada, sem laços; o fim da lista é o caso-base."""
    if indice >= len(produtos):
        return None
    if produtos[indice]["codigo"] == codigo:
        return produtos[indice]
    return buscar_produto_recursivo(produtos, codigo, indice + 1)


def calcular_valor_estoque_recursivo(produtos, indice=0):
    """Soma preço atual vezes quantidade ao retornar de cada chamada."""
    if indice >= len(produtos):
        return Decimal("0")
    produto = produtos[indice]
    return (produto["preco"] * produto["quantidade"]
            + calcular_valor_estoque_recursivo(produtos, indice + 1))


def verificar_estoque(produto):
    if produto["quantidade"] == 0:
        return "Sem estoque"
    if produto["quantidade"] <= produto["minimo"]:
        return "Estoque baixo"
    return "Estoque adequado"


def mostrar_produto(produto):
    print(f"\nCódigo: {produto['codigo']} | Produto: {produto['nome']}")
    print(f"Categoria: {produto['categoria']} | Preço: {dinheiro(produto['preco'])}")
    print(f"Quantidade: {produto['quantidade']} | Mínimo: {produto['minimo']}")
    print(f"Situação: {verificar_estoque(produto)} | Unidades vendidas: {produto['vendidas']}")


def solicitar_produto(produtos):
    produto = buscar_produto(produtos, ler_texto("Código do produto: "))
    if produto is None:
        print("Produto não encontrado.")
    return produto


def cadastrar_produto(produtos):
    codigo = ler_texto("Código: ")
    if buscar_produto(produtos, codigo) is not None:
        print("Código já cadastrado. Cadastro não realizado.")
        return
    produtos.append({
        "codigo": codigo,
        "nome": ler_texto("Nome: "),
        "categoria": ler_texto("Categoria: "),
        "preco": ler_preco("Preço de venda: "),
        "quantidade": ler_inteiro("Quantidade inicial: "),
        "minimo": ler_inteiro("Estoque mínimo: "),
        "vendidas": 0,
    })
    print("Produto cadastrado.")


def listar_produtos(produtos):
    if not produtos:
        print("Nenhum produto cadastrado.")
    for produto in produtos:
        mostrar_produto(produto)


def consultar_produto(produtos):
    produto = solicitar_produto(produtos)
    if produto is not None:
        mostrar_produto(produto)


def registrar_entrada(produtos):
    produto = solicitar_produto(produtos)
    if produto is None:
        return
    quantidade = ler_inteiro("Quantidade de entrada: ", 1)
    anterior = produto["quantidade"]
    produto["quantidade"] += quantidade
    print(f"Anterior: {anterior} | Entrada: {quantidade} | Novo saldo: {produto['quantidade']}")


def registrar_venda(produtos, vendas):
    produto = solicitar_produto(produtos)
    if produto is None:
        return
    quantidade = ler_inteiro("Quantidade vendida: ", 1)
    if quantidade > produto["quantidade"]:
        print("Estoque insuficiente. Venda não realizada.")
        return
    print("1 - Manhã | 2 - Tarde | 3 - Noite | 4 - Madrugada")
    periodo = ler_inteiro("Período: ", 1, 4) - 1
    total = produto["preco"] * quantidade
    vendas.append({"codigo": produto["codigo"], "quantidade": quantidade,
                   "preco": produto["preco"], "total": total, "periodo": periodo,
                   "categoria": produto["categoria"]})
    produto["quantidade"] -= quantidade
    produto["vendidas"] += quantidade
    print("\nVENDA REALIZADA")
    print(f"Produto: {produto['nome']} | Quantidade: {quantidade}")
    print(f"Preço unitário: {dinheiro(produto['preco'])} | Total: {dinheiro(total)}")
    print(f"Período: {PERIODOS[periodo]} | Estoque restante: {produto['quantidade']}")


def listar_estoque_baixo(produtos):
    alertas = [p for p in produtos if p["quantidade"] <= p["minimo"]]
    if not alertas:
        print("Não existem produtos em situação de alerta.")
    for produto in alertas:
        mostrar_produto(produto)


def resumo_vendas(produtos, vendas):
    """Calcula os indicadores diretamente a partir dos registros de venda."""
    faturamento = sum((v["total"] for v in vendas), Decimal("0"))
    return {
        "produtos": len(produtos), "operacoes": len(vendas),
        "unidades": sum(v["quantidade"] for v in vendas),
        "faturamento": faturamento,
        "ticket": faturamento / len(vendas) if vendas else Decimal("0"),
        "alertas": sum(p["quantidade"] <= p["minimo"] for p in produtos),
    }


def mostrar_resumo(produtos, vendas):
    resumo = resumo_vendas(produtos, vendas)
    print(f"Produtos: {resumo['produtos']} | Operações de venda: {resumo['operacoes']}")
    print(f"Unidades vendidas: {resumo['unidades']} | Produtos em alerta: {resumo['alertas']}")
    print(f"Faturamento: {dinheiro(resumo['faturamento'])} | Ticket médio: {dinheiro(resumo['ticket'])}")
    if not vendas:
        print("Nenhuma venda registrada.")


def alterar_produto(produtos):
    produto = solicitar_produto(produtos)
    if produto is None:
        return
    while True:
        print("1 - Nome | 2 - Categoria | 3 - Preço | 4 - Estoque mínimo | 0 - Voltar")
        match ler_inteiro("Campo a alterar: ", 0, 4):
            case 1:
                produto["nome"] = ler_texto("Novo nome: ")
            case 2:
                produto["categoria"] = ler_texto("Nova categoria: ")
            case 3:
                produto["preco"] = ler_preco("Novo preço: ")
            case 4:
                produto["minimo"] = ler_inteiro("Novo estoque mínimo: ")
            case 0:
                return
        print("Cadastro atualizado. Código e quantidade permanecem preservados.")


def excluir_produto(produtos, vendas):
    produto = solicitar_produto(produtos)
    if produto is None:
        return
    if any(v["codigo"] == produto["codigo"] for v in vendas):
        print("Não é possível excluir um produto com histórico de vendas.")
        return
    if input(f"Excluir {produto['nome']}? Digite S para confirmar: ").strip().upper() == "S":
        produtos.remove(produto)
        print("Produto excluído.")
    else:
        print("Exclusão cancelada.")


def construir_matriz(produtos, vendas):
    """Retorna listas aninhadas: linhas na ordem dos produtos, quatro períodos."""
    matriz = [[0, 0, 0, 0] for produto in produtos]
    for linha, produto in enumerate(produtos):
        for venda in vendas:
            if venda["codigo"] == produto["codigo"]:
                matriz[linha][venda["periodo"]] += venda["quantidade"]
    return matriz


def mostrar_matriz(produtos, vendas):
    if not produtos:
        print("Nenhum produto cadastrado.")
        return
    matriz = construir_matriz(produtos, vendas)
    print(f"{'Código / Produto':<32} {'Manhã':>8} {'Tarde':>8} {'Noite':>8} {'Madrug.':>8} {'Total':>8}")
    for produto, linha in zip(produtos, matriz):
        rotulo = f"{produto['codigo']} / {produto['nome']}"
        print(f"{rotulo:<32}" + "".join(f"{n:>9}" for n in linha) + f"{sum(linha):>9}")
    totais = [sum(linha[coluna] for linha in matriz) for coluna in range(4)]
    print(f"{'Total por período':<32}" + "".join(f"{n:>9}" for n in totais) + f"{sum(totais):>9}")


def ranking_produtos(produtos, vendas):
    """Gera uma nova lista, sem mudar a ordem do cadastro; desempata pelo nome."""
    ranking = []
    for produto in produtos:
        registros = [v for v in vendas if v["codigo"] == produto["codigo"]]
        quantidade = sum(v["quantidade"] for v in registros)
        if quantidade:
            ranking.append({"produto": produto, "quantidade": quantidade,
                            "faturamento": sum((v["total"] for v in registros), Decimal("0"))})
    return sorted(ranking, key=lambda item: (-item["quantidade"], item["produto"]["nome"].casefold()))


def mostrar_ranking(produtos, vendas):
    ranking = ranking_produtos(produtos, vendas)
    if not ranking:
        print("Nenhuma venda registrada.")
    for posicao, item in enumerate(ranking, 1):
        produto = item["produto"]
        print(f"{posicao}º | {produto['codigo']} | {produto['nome']} | {produto['categoria']} | "
              f"{item['quantidade']} unidades | {dinheiro(item['faturamento'])}")


def analise_estatistica(produtos, vendas):
    mostrar_resumo(produtos, vendas)
    valor = sum((p["preco"] * p["quantidade"] for p in produtos), Decimal("0"))
    print(f"Valor estimado do estoque (preços atuais de venda): {dinheiro(valor)}")
    ranking = ranking_produtos(produtos, vendas)
    if not ranking:
        return
    menos = min(ranking, key=lambda item: (item["quantidade"], item["produto"]["nome"].casefold()))
    print(f"Mais vendido: {ranking[0]['produto']['nome']} ({ranking[0]['quantidade']} unidades)")
    print(f"Menos vendido, entre os que venderam: {menos['produto']['nome']} ({menos['quantidade']} unidades)")
    for titulo, venda in (("Maior venda", max(vendas, key=lambda v: v["total"])),
                          ("Menor venda", min(vendas, key=lambda v: v["total"]))):
        produto = buscar_produto(produtos, venda["codigo"])
        print(f"{titulo}: {produto['nome']} | {venda['quantidade']} unidades | {dinheiro(venda['total'])}")


def comparar_buscas(produtos):
    codigo = ler_texto("Código: ")
    convencional = buscar_produto(produtos, codigo)
    recursivo = buscar_produto_recursivo(produtos, codigo)
    print(f"Busca convencional e recursiva concordam: {convencional == recursivo}")
    if recursivo is None:
        print("Produto não encontrado (None).")
    else:
        mostrar_produto(recursivo)


def relatorio_consolidado(produtos, vendas):
    analise_estatistica(produtos, vendas)
    print(f"Categorias existentes: {len({p['categoria'].casefold() for p in produtos})}")
    print(f"Unidades disponíveis: {sum(p['quantidade'] for p in produtos)}")
    ranking = ranking_produtos(produtos, vendas)
    if not ranking:
        print("Produto, categoria e período de maior movimento: sem vendas.")
        return
    maior = sorted(ranking, key=lambda item: (-item["faturamento"], item["produto"]["nome"].casefold()))[0]
    print(f"Produto com maior faturamento: {maior['produto']['nome']} | {dinheiro(maior['faturamento'])}")
    # Usa a categoria registrada no momento da venda, preservando o histórico.
    categorias = {}
    nomes = {}
    for venda in vendas:
        chave = venda["categoria"].casefold()
        nomes.setdefault(chave, venda["categoria"])
        categorias[chave] = categorias.get(chave, Decimal("0")) + venda["total"]
    categoria = sorted(categorias, key=lambda chave: (-categorias[chave], chave))[0]
    print(f"Categoria com maior faturamento: {nomes[categoria]} | {dinheiro(categorias[categoria])}")
    matriz = construir_matriz(produtos, vendas)
    totais = [sum(linha[coluna] for linha in matriz) for coluna in range(4)]
    periodo = max(range(4), key=lambda indice: totais[indice])
    print(f"Período com mais unidades vendidas: {PERIODOS[periodo]} ({totais[periodo]})")


def exibir_menu():
    print("""\nSTOCKPY
1 - Cadastrar produto
2 - Listar produtos
3 - Consultar produto
4 - Registrar entrada no estoque
5 - Registrar venda
6 - Consultar produtos com estoque baixo
7 - Consultar resumo de vendas
8 - Alterar cadastro de produto
9 - Excluir produto
10 - Visualizar matriz de vendas
11 - Consultar análise estatística
12 - Consultar ranking de produtos
13 - Realizar busca recursiva
14 - Calcular valor do estoque por recursão
15 - Gerar relatório consolidado
0 - Encerrar aplicação""")


def main():
    produtos = []
    vendas = []
    while True:
        exibir_menu()
        match input("Informe a opção desejada: ").strip():
            case "1": cadastrar_produto(produtos)
            case "2": listar_produtos(produtos)
            case "3": consultar_produto(produtos)
            case "4": registrar_entrada(produtos)
            case "5": registrar_venda(produtos, vendas)
            case "6": listar_estoque_baixo(produtos)
            case "7": mostrar_resumo(produtos, vendas)
            case "8": alterar_produto(produtos)
            case "9": excluir_produto(produtos, vendas)
            case "10": mostrar_matriz(produtos, vendas)
            case "11": analise_estatistica(produtos, vendas)
            case "12": mostrar_ranking(produtos, vendas)
            case "13": comparar_buscas(produtos)
            case "14": print("Valor do estoque:", dinheiro(calcular_valor_estoque_recursivo(produtos)))
            case "15": relatorio_consolidado(produtos, vendas)
            case "0":
                print("Aplicação encerrada. Os dados desta sessão não serão salvos.")
                break
            case _: print("Opção inválida. Escolha uma opção do menu.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nAplicação encerrada. Os dados desta sessão não serão salvos.")
