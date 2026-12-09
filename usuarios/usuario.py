# usuario.py — a classe Usuario: quem é a pessoa e o que ela pode fazer
# A senha nunca fica guardada como foi digitada: guardamos só o resumo (hash).

import hashlib
import secrets

from usuarios.papeis import PERMISSOES


class Usuario:
    # Construtor: matrícula, nome, senha e a lista de papéis
    def __init__(self, matricula, nome, senha, papeis, supervisor=None):
        self.matricula = matricula
        self.nome = nome
        self.papeis = papeis               # ex.: ["solicitante", "supervisor"]
        self.supervisor = supervisor       # matrícula de quem aprova os pedidos dele
        self.situacao = "ativo"            # pendente, ativo, recusado ou inativo
        # O _ na frente avisa: atributo interno, ninguém de fora mexe
        self._sal = secrets.token_hex(8)
        self._senha_hash = self._resumir(senha)

    # Transforma a senha em um resumo que não dá para desfazer
    def _resumir(self, senha):
        texto = (self._sal + senha).encode("utf-8")
        return hashlib.sha256(texto).hexdigest()

    # True se a senha digitada bate com a guardada
    def conferir_senha(self, senha):
        return self._resumir(senha) == self._senha_hash

    # True se a pessoa tem esse papel
    def tem_papel(self, papel):
        return papel in self.papeis

    # True se algum dos papéis dela dá essa permissão (e o cadastro está ativo)
    def pode(self, permissao):
        if self.situacao != "ativo":
            return False
        for papel in self.papeis:
            if permissao in PERMISSOES[papel]:
                return True
        return False

    # Junta as permissões de todos os papéis, sem repetir
    def permissoes(self):
        lista = []
        for papel in self.papeis:
            for permissao in PERMISSOES[papel]:
                if permissao not in lista:
                    lista.append(permissao)
        return lista

    # Troca a senha, só se a atual estiver certa
    def trocar_senha(self, atual, nova):
        if not self.conferir_senha(atual):
            return False
        self._senha_hash = self._resumir(nova)
        return True

    # Os dados que podem sair na API — a senha nunca entra aqui
    def para_dicionario(self):
        return {
            "matricula": self.matricula,
            "nome": self.nome,
            "papeis": self.papeis,
            "permissoes": self.permissoes(),
            "supervisor": self.supervisor,
            "situacao": self.situacao,
        }
