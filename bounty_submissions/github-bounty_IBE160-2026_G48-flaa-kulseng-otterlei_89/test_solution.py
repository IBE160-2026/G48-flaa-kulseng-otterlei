import pytest
from solution import validar_brev, gerar_brev_seguro


class TestValidarBrev:
    """Testes para a função validar_brev."""
    
    def test_brev_valido_sem_fatos_novos(self):
        """Testa breve que apenas resume a CV."""
        cv = "Jeg liker å programmere i Python."
        breve = "Jeg liker å programmere i Python."
        resultado = validar_brev(breve, cv)
        assert resultado['valido'] is True
        assert len(resultado['erros']) == 0
    
    def test_brev_com_fato_novo_frequencia(self):
        """Testa breve com afirmação de frequência não presente na CV."""
        cv = "Jeg liker å programmere i Python."
        breve = "Jeg bruker Git og GitHub hver dag."
        resultado = validar_brev(breve, cv)
        assert resultado['valido'] is False
        assert any('frequência' in erro for erro in resultado['erros'])
    
    def test_brev_com_fato_novo_mais_usado(self):
        """Testa breve com afirmação de 'mais usado' não presente na CV."""
        cv = "Jeg liker å programmere i Python."
        breve = "Python er språket jeg har brukt mest."
        resultado = validar_brev(breve, cv)
        assert resultado['valido'] is False
        assert any('mais usado' in erro for erro in resultado['erros'])
    
    def test_brev_com_fato_novo_ferramenta(self):
        """Testa breve com ferramenta não mencionada na CV."""
        cv = "Jeg liker å programmere i Python."
        breve = "Jeg bruker Git og GitHub hver dag."
        resultado = validar_brev(breve, cv)
        assert resultado['valido'] is False
        assert any('Git' in erro for erro in resultado['erros'])
    
    def test_brev_valido_com_ferramenta_na_cv(self):
        """Testa breve com ferramenta que está presente na CV."""
        cv = "Jeg liker å programmere i Python. Jeg bruker Git."
        breve = "Jeg bruker Git."
        resultado = validar_brev(breve, cv)
        assert resultado['valido'] is True
    
    def test_brev_vazio(self):
        """Testa breve vazio."""
        cv = "Jeg liker å programmere i Python."
        breve = ""
        resultado = validar_brev(breve, cv)
        assert resultado['valido'] is True
    
    def test_brev_em_ingles_com_fato_novo(self):
        """Testa breve em inglês com fato novo."""
        cv = "I like programming in Python."
        breve = "Python is the language I have used most."
        resultado = validar_brev(breve, cv)
        assert resultado['valido'] is False


class TestGerarBrevSeguro:
    """Testes para a função gerar_brev_seguro."""
    
    def test_gerar_brev_noruegues(self):
        """Testa geração de breve em norueguês."""
        cv = "Jeg liker å programmere i Python."
        breve = gerar_brev_seguro(cv, 'nb')
        assert 'Python' in breve
        assert 'Jeg liker' in breve
    
    def test_gerar_brev_ingles(self):
        """Testa geração de breve em inglês."""
        cv = "I like programming in Python."
        breve = gerar_brev_seguro(cv, 'en')
        assert 'Python' in breve
        assert 'I like' in breve
    
    def test_gerar_brev_sem_fatos_novos(self):
        """Testa que o breve gerado não contém fatos novos."""
        cv = "Jeg liker å programmere i Python."
        breve = gerar_brev_seguro(cv, 'nb')
        resultado = validar_brev(breve, cv)
        assert resultado['valido'] is True
