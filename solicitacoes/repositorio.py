# solicitacoes/repositorio.py — onde as solicitações de compra ficam guardadas

 

_pedidos = []

 

 

# Próximo número no formato do sistema: 2026-0001, 2026-0002...

def proximo_numero():

    return "2026-" + str(len(_pedidos) + 1).zfill(4)

 

 

# Devolve a SolicitacaoCompra com esse número, ou None

def buscar(numero):

    for p in _pedidos:

        if p.numero == numero:

            return p

    return None

 

 

# Devolve todas as solicitações

def listar():

    return _pedidos

 

 

# Guarda uma solicitação nova

def salvar(pedido):

    _pedidos.append(pedido)

    # solicitacoes/repositorio.py — onde as solicitações de compra ficam guardadas

# Agora no MySQL, em três tabelas: solicitacoes (o pedido), solicitacao_itens

# e solicitacao_historico. As funções têm o mesmo nome de quando era lista.

 

from datetime import date

 

from banco.conexao import conectar

from solicitacoes.solicitacao import SolicitacaoCompra

 

# O começo de todo SELECT da tabela solicitacoes (para não repetir)

_COLUNAS = ("SELECT numero, unidade, solicitante, supervisor, status "

            "FROM solicitacoes")

 

 

# Próximo número no formato do sistema: 2026-0001, 2026-0002...

# Olha o maior número do ano que já está no banco e soma 1.

def proximo_numero():

    ano = str(date.today().year)

    with conectar() as conexao:

        with conexao.cursor() as cursor:

            cursor.execute("SELECT MAX(numero) FROM solicitacoes "

                           "WHERE numero LIKE %s", (ano + "-%",))

            ultimo = cursor.fetchone()[0]

    if ultimo is None:                       # nenhum pedido neste ano

        sequencia = 1

    else:                                    # "2026-0002" → 2 → 3

        sequencia = int(ultimo.split("-")[1]) + 1

    return ano + "-" + str(sequencia).zfill(4)

 

 

# Busca os itens e o histórico de uma linha e monta o objeto

def _montar(cursor, linha):

    cursor.execute("SELECT codigo, nome, quantidade FROM solicitacao_itens "

                   "WHERE numero = %s ORDER BY ordem", (linha["numero"],))

    itens = cursor.fetchall()

    cursor.execute("SELECT status, quem, nota FROM solicitacao_historico "

                   "WHERE numero = %s ORDER BY ordem", (linha["numero"],))

    historico = cursor.fetchall()

    return SolicitacaoCompra.do_banco(linha, itens, historico)

# Grava o status novo e as linhas novas do histórico

def atualizar(pedido):

    with conectar() as conexao:

        with conexao.cursor() as cursor:

            cursor.execute("UPDATE solicitacoes SET status = %s WHERE numero = %s",

                           (pedido.status, pedido.numero))

            cursor.execute("SELECT COUNT(*) FROM solicitacao_historico "

                           "WHERE numero = %s", (pedido.numero,))

            ja_gravadas = cursor.fetchone()[0]

            _gravar_historico(cursor, pedido, ja_gravadas)

        conexao.commit()