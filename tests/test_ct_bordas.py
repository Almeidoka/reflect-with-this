"""CT-014 a CT-017 — limites da tela.

[TC-14] CT-014  [TC-15] CT-015  [TC-16] CT-016  [TC-17] CT-017
"""
from config.settings import SCREEN_HEIGHT, SCREEN_WIDTH
from tests.helpers import DOWN, LEFT, RIGHT, UP, GameTestCase

DOIS_SEGUNDOS = 120
QUATRO_SEGUNDOS = 240  # tempo de sobra para atravessar a tela inteira


class TestCT014BordasEsquerdaDireita(GameTestCase):
    def test_ct014_borda_esquerda(self):
        self.hold(LEFT, frames=QUATRO_SEGUNDOS, on_frame=self.assertInsideScreen)
        self.assertEqual(self.player.rect.left, 0)
        self.hold(LEFT, frames=DOIS_SEGUNDOS, on_frame=self.assertInsideScreen)
        self.assertEqual(self.player.rect.left, 0)

    def test_ct014_borda_direita(self):
        self.hold(RIGHT, frames=QUATRO_SEGUNDOS, on_frame=self.assertInsideScreen)
        self.assertEqual(self.player.rect.right, SCREEN_WIDTH)
        self.hold(RIGHT, frames=DOIS_SEGUNDOS, on_frame=self.assertInsideScreen)
        self.assertEqual(self.player.rect.right, SCREEN_WIDTH)


class TestCT015BordasSuperiorInferior(GameTestCase):
    def test_ct015_borda_superior(self):
        self.hold(UP, frames=QUATRO_SEGUNDOS, on_frame=self.assertInsideScreen)
        self.assertEqual(self.player.rect.top, 0)
        self.hold(UP, frames=DOIS_SEGUNDOS, on_frame=self.assertInsideScreen)
        self.assertEqual(self.player.rect.top, 0)

    def test_ct015_borda_inferior(self):
        self.hold(DOWN, frames=QUATRO_SEGUNDOS, on_frame=self.assertInsideScreen)
        self.assertEqual(self.player.rect.bottom, SCREEN_HEIGHT)
        self.hold(DOWN, frames=DOIS_SEGUNDOS, on_frame=self.assertInsideScreen)
        self.assertEqual(self.player.rect.bottom, SCREEN_HEIGHT)


class TestCT016Cantos(GameTestCase):
    def test_ct016_quatro_cantos(self):
        w, h = self.player.rect.size
        cantos = {
            "superior esquerdo": ((LEFT, UP), (0, 0)),
            "superior direito": ((RIGHT, UP), (SCREEN_WIDTH - w, 0)),
            "inferior esquerdo": ((LEFT, DOWN), (0, SCREEN_HEIGHT - h)),
            "inferior direito": ((RIGHT, DOWN), (SCREEN_WIDTH - w, SCREEN_HEIGHT - h)),
        }
        for nome, (teclas, topleft) in cantos.items():
            with self.subTest(canto=nome):
                self.reset_player()
                self.hold(*teclas, frames=QUATRO_SEGUNDOS * 2,
                          on_frame=self.assertInsideScreen)
                self.assertEqual(self.player.rect.topleft, topleft)


class TestCT017DeslizarNaBorda(GameTestCase):
    def test_ct017_encostado_na_direita_direita_mais_baixo_desliza_para_baixo(self):
        self.player.rect.right = SCREEN_WIDTH
        self.player.rect.centery = SCREEN_HEIGHT // 2
        y0 = self.player.rect.y
        self.hold(RIGHT, DOWN, frames=60, on_frame=self.assertInsideScreen)
        self.assertEqual(self.player.rect.right, SCREEN_WIDTH)  # não sai
        self.assertGreater(self.player.rect.y, y0)              # desliza

    def test_ct017_encostado_embaixo_esquerda_mais_baixo_desliza_para_esquerda(self):
        self.player.rect.bottom = SCREEN_HEIGHT
        self.player.rect.centerx = SCREEN_WIDTH // 2
        x0 = self.player.rect.x
        self.hold(LEFT, DOWN, frames=60, on_frame=self.assertInsideScreen)
        self.assertEqual(self.player.rect.bottom, SCREEN_HEIGHT)
        self.assertLess(self.player.rect.x, x0)
