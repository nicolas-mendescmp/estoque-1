# produtos/servico.py — as regras de produtos e estoque

 

from api.erros import nao_encontrado, proibido, recusado

from produtos import repositorio as repo

 

 

# Qualquer pessoa logada vê o estoque

def listar(quem):

    if not quem.pode("ver_produtos"):

        raise proibido()

    return repo.almoxarifado().listar()

