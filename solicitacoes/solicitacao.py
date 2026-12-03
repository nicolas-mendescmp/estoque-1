
# solicitacao.py — classe SolicitacaoCompra
# Cada mudança de status confere quem está mexendo.
# Os métodos devolvem None quando dão certo ou uma mensagem quando são recusados.

# Status da solicitação
AGUARDANDO = "aguardando_aprovacao"
REPROVADO = "sem_aprovacao_gestor"
SOLICITADO = "solicitado"
RECEBIDO = "recebido"
ENTREGUE = "entregue"
CANCELADO = "cancelado"

# Ordem das etapas e status que encerram o pedido
ANDAMENTO = [SOLICITADO, RECEBIDO, ENTREGUE]
ENCERRADOS = [ENTREGUE, CANCELADO]


class SolicitacaoCompra:

    # Construtor da solicitação
    def __init__(self, numero, unidade, solicitante, supervisor):
        self.numero = numero
        self.unidade = unidade
        self.solicitante = solicitante
        self.supervisor = supervisor
        self.itens = []
        self.status = AGUARDANDO
        self.historico = []
        self._registrar(solicitante, "Solicitação aberta")

    # Registra as alterações no histórico
    def _registrar(self, quem, nota):
        self.historico.append({
            "status": self.status,
            "quem": quem,
            "nota": nota
        })

    # Adiciona itens enquanto a solicitação aguarda aprovação
    def adicionar_item(self, codigo, nome, quantidade):
        if self.status != AGUARDANDO:
            return "Depois de aprovada, a solicitação não recebe itens novos."

        if quantidade <= 0:
            return "A quantidade precisa ser maior que zero."

        self.itens.append({
            "codigo": codigo,
            "nome": nome,
            "quantidade": quantidade
        })
        return None

    # Aprova a solicitação
    def aprovar(self, usuario):
        if not usuario.pode("aprovar_pedido") or usuario.matricula != self.supervisor:
            return "Só o supervisor desta solicitação pode aprová-la."

        if self.status != AGUARDANDO:
            return "Só dá para aprovar o que está aguardando aprovação."

        if len(self.itens) == 0:
            return "A solicitação não tem itens."

        self.status = SOLICITADO
        self._registrar(usuario.matricula, "Aprovada")
        return None

    # Reprova a solicitação
    def reprovar(self, usuario, motivo):
        if not usuario.pode("aprovar_pedido") or usuario.matricula != self.supervisor:
            return "Só o supervisor desta solicitação pode reprová-la."

        if self.status != AGUARDANDO:
            return "Só dá para reprovar o que está aguardando aprovação."

        if motivo.strip() == "":
            return "Informe o motivo da reprovação."

        self.status = REPROVADO
        self._registrar(usuario.matricula, motivo)
        return None

    # Avança a solicitação para a próxima etapa
    def avancar(self, usuario):
        if not usuario.pode("andamento_pedido"):
            return "Só o almoxarifado mexe no andamento da compra."

        if self.status not in ANDAMENTO or self.status == ENTREGUE:
            return "Esta solicitação não está em andamento."

        posicao = ANDAMENTO.index(self.status)
        self.status = ANDAMENTO[posicao + 1]
        self._registrar(usuario.matricula, "Etapa concluída")
        return None

    # Cancela a solicitação
    def cancelar(self, usuario, motivo):
        if self.status in ENCERRADOS:
            return "Esta solicitação já está encerrada."

        if not usuario.pode("cancelar_pedido"):
            if usuario.matricula != self.solicitante:
                return "Só quem abriu ou o almoxarifado pode cancelar."

            if self.status not in [AGUARDANDO, REPROVADO]:
                return "Depois de aprovada, só o almoxarifado pode cancelar."

        self.status = CANCELADO
        self._registrar(usuario.matricula, motivo)
        return None

    # Devolve os dados da solicitação em formato de dicionário
    def para_dicionario(self):
        return {
            "numero": self.numero,
            "unidade": self.unidade,
            "solicitante": self.solicitante,
            "supervisor": self.supervisor,
            "status": self.status,
            "itens": self.itens,
            "historico": self.historico
        }

# Monta a SolicitacaoCompra com o que veio do banco. O construtor já

    # registra "Solicitação aberta"; aqui trocamos tudo pelo que estava gravado.

    @classmethod

    def do_banco(cls, linha, itens, historico):

        pedido = cls(linha["numero"], linha["unidade"],

                     linha["solicitante"], linha["supervisor"])

        pedido.status = linha["status"]

        pedido.itens = itens

        pedido.historico = historico

        return pedido

