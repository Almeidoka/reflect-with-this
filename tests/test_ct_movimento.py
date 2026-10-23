"""CT-005 a CT-013 — movimento do jogador.

[TC-5] CT-005  [TC-6] CT-006  [TC-7] CT-007*  [TC-8] CT-008*  [TC-9] CT-009
[TC-10] CT-010  [TC-11] CT-011  [TC-12] CT-012  [TC-13] CT-013

* No Testiny, TC-7 e TC-8 estão com o título "CT-006 ..." (numeração repetida);
  aqui foram chamados de CT-007 (cima) e CT-008 (baixo).
"""
import math

from config.settings import PLAYER_SPEED
from tests.helpers import (A, CENTER, D, DOWN, DT, LEFT, RIGHT, S, UP, W,
                           GameTestCase)

FRAMES = 30  # meio segundo
ESPERADO = PLAYER_SPEED * DT * FRAMES  # 150 px


class _DirecaoMixin:
    """Verifica um movimento em uma direção (setas e letras)."""

    def checar(self, teclas, sinal_x, sinal_y):
        for tecla in teclas:
            with self.subTest(tecla=tecla):
                dx, dy = self.distance_moved(tecla, frames=FRAMES)
                # direção correta
                self.assertEqual(int(math.copysign(1, dx)) if dx else 0, sinal_x)
                self.assertEqual(int(math.copysign(1, dy)) if dy else 0, sinal_y)
                # distância compatível com PLAYER_SPEED (tolerância de 25%)
                self.assertAlmostEqual(abs(dx) + abs(dy), ESPERADO,
                                       delta=ESPERADO * 0.25)
                # ao soltar, para
                pos = self.player.rect.center
                self.hold(frames=10)
                self.assertEqual(self.player.rect.center, pos)


class TestCT005Esquerda(_DirecaoMixin, GameTestCase):
    def test_ct005_mover_para_esquerda_seta_e_a(self):
        self.checar((LEFT, A), -1, 0)


class TestCT006Direita(_DirecaoMixin, GameTestCase):
    def test_ct006_mover_para_direita_seta_e_d(self):
        self.checar((RIGHT, D), 1, 0)


class TestCT007Cima(_DirecaoMixin, GameTestCase):
    def test_ct007_mover_para_cima_seta_e_w(self):
        self.checar((UP, W), 0, -1)


class TestCT008Baixo(_DirecaoMixin, GameTestCase):
    def test_ct008_mover_para_baixo_seta_e_s(self):
        self.checar((DOWN, S), 0, 1)


class TestCT009DiagonalNormalizada(GameTestCase):
    """CT-009 Movimento diagonal com velocidade normalizada (Alta)."""

    COMBINACOES = {
        "direita+baixo": (RIGHT, DOWN),
        "esquerda+cima": (LEFT, UP),
        "esquerda+baixo": (LEFT, DOWN),
        "direita+cima": (RIGHT, UP),
    }

    def test_ct009_vetor_de_velocidade_tem_modulo_igual_a_speed(self):
        for nome, teclas in self.COMBINACOES.items():
            with self.subTest(diagonal=nome):
                self.reset_player()
                self.hold(*teclas, frames=1)
                self.assertAlmostEqual(self.player.velocity.length(),
                                       PLAYER_SPEED, places=3)

    def test_ct009_distancia_diagonal_igual_a_reta_em_1_segundo(self):
        dx, dy = self.distance_moved(RIGHT, frames=60)
        reta = math.hypot(dx, dy)
        for nome, teclas in self.COMBINACOES.items():
            with self.subTest(diagonal=nome):
                dx, dy = self.distance_moved(*teclas, frames=60)
                diagonal = math.hypot(dx, dy)
                self.assertAlmostEqual(diagonal / reta, 1.0, delta=0.05,
                                       msg=f"reta={reta:.1f}px diagonal={diagonal:.1f}px")


class TestCT010TeclasOpostas(GameTestCase):
    """CT-010 Teclas opostas pressionadas juntas (Média)."""

    def test_ct010_esquerda_e_direita_juntas_sem_erro_e_dentro_da_tela(self):
        self.hold(LEFT, RIGHT, frames=60)
        self.assertInsideScreen()

    def test_ct010_cima_e_baixo_juntos_sem_erro_e_dentro_da_tela(self):
        self.hold(UP, DOWN, frames=60)
        self.assertInsideScreen()

    def test_ct010_comportamento_e_deterministico(self):
        # Hoje a ordem do código decide: direita/baixo vencem. O teste só exige
        # que o resultado seja sempre o mesmo (sem tremor nem erro).
        resultados = {self.distance_moved(LEFT, RIGHT, frames=20) for _ in range(3)}
        self.assertEqual(len(resultados), 1)


class TestCT011TeclasEquivalentes(GameTestCase):
    """CT-011 Seta e letra da mesma direção / direções opostas (Baixa)."""

    def test_ct011_esquerda_com_d_sem_erro_e_dentro_da_tela(self):
        self.hold(LEFT, D, frames=60)
        self.assertInsideScreen()

    def test_ct011_esquerda_com_a_nao_dobra_a_velocidade(self):
        so_seta = self.distance_moved(LEFT, frames=30)
        seta_e_letra = self.distance_moved(LEFT, A, frames=30)
        self.assertEqual(seta_e_letra, so_seta)


class TestCT012ParadaImediata(GameTestCase):
    """CT-012 Parada imediata ao soltar a tecla (Média)."""

    def test_ct012_para_no_quadro_seguinte_ao_soltar(self):
        self.hold(RIGHT, frames=60)
        self.assertGreater(self.player.rect.centerx, CENTER[0])
        pos = self.player.rect.center
        self.hold(frames=1)
        self.assertEqual(self.player.rect.center, pos)
        self.assertEqual(self.player.velocity.length(), 0)

    def test_ct012_continua_parado_depois(self):
        self.hold(RIGHT, frames=30)
        pos = self.player.rect.center
        self.hold(frames=120)
        self.assertEqual(self.player.rect.center, pos)


class TestCT013MudancaRapidaDeDirecao(GameTestCase):
    """CT-013 Mudança rápida de direção (Baixa)."""

    def test_ct013_alternar_direcoes_e_soltar_tudo(self):
        sequencia = [(LEFT,), (UP,), (RIGHT,), (DOWN,), ()] * 40
        for teclas in sequencia:
            self.hold(*teclas, frames=3, on_frame=self.assertInsideScreen)
            self.assertIn(round(self.player.velocity.length(), 3),
                          (0, PLAYER_SPEED))
        # soltou tudo: fica parado
        pos = self.player.rect.center
        self.hold(frames=10)
        self.assertEqual(self.player.rect.center, pos)


class TestSimetriaComDtReal(GameTestCase):
    """Extra (CT-005/CT-006): o jogo usa dt = clock.tick(60)/1000, ou seja,
    0.016 ou 0.017 s, não exatamente 1/60. Ir para a esquerda e para a direita
    pelo mesmo tempo deveria percorrer a mesma distância."""

    def test_extra_esquerda_e_direita_percorrem_a_mesma_distancia(self):
        for dt in (0.016, 0.017):
            with self.subTest(dt=dt):
                esq = abs(self.distance_moved(LEFT, frames=60, dt=dt)[0])
                dire = abs(self.distance_moved(RIGHT, frames=60, dt=dt)[0])
                self.assertAlmostEqual(esq, dire, delta=PLAYER_SPEED * 0.02,
                                       msg=f"esquerda={esq}px direita={dire}px")

    def test_extra_cima_e_baixo_percorrem_a_mesma_distancia(self):
        for dt in (0.016, 0.017):
            with self.subTest(dt=dt):
                cima = abs(self.distance_moved(UP, frames=60, dt=dt)[1])
                baixo = abs(self.distance_moved(DOWN, frames=60, dt=dt)[1])
                self.assertAlmostEqual(cima, baixo, delta=PLAYER_SPEED * 0.02,
                                       msg=f"cima={cima}px baixo={baixo}px")
