"""CT-018 (desempenho) e CT-020 (teclas e mouse sem função).

[TC-18] CT-018  [TC-20] CT-020
"""
import unittest

import pygame

from config.settings import FPS
from tests.helpers import (CENTER, DT, GameTestCase, FakeKeys, measure_fps)


class TestCT018TaxaDeQuadros(unittest.TestCase):
    """CT-018 Taxa de quadros estável (60 FPS) (Média / Performance)."""

    def test_ct018_configuracao_de_fps_e_60(self):
        self.assertEqual(FPS, 60)

    def test_ct018_game_run_mantem_cerca_de_60_fps_por_3_segundos(self):
        r = measure_fps(duration_ms=3000)
        fps = r["frames"] / r["elapsed"]
        # pygame arredonda o atraso do Clock para ms inteiros (~62 FPS reais);
        # aceitamos ±10% em torno de 60.
        self.assertAlmostEqual(fps, 60, delta=6, msg=f"FPS medido: {fps:.1f}")
        # nenhum quadro travou mais que ~100 ms
        self.assertLess(r["max_dt"], 0.1, msg=f"maior dt: {r['max_dt']:.3f}s")


class TestCT020EntradasSemFuncao(GameTestCase):
    """CT-020 Teclas e mouse sem função (Baixa / Regression)."""

    TECLAS = [pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE, pygame.K_TAB] + [
        getattr(pygame, f"K_F{i}") for i in range(1, 13)
    ]

    def _eventos(self):
        for k in self.TECLAS:
            yield pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)
            yield pygame.event.Event(pygame.KEYUP, key=k, mod=0, unicode="", scancode=0)
        for botao in range(1, 6):
            yield pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(100, 100), button=botao)
            yield pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(100, 100), button=botao)
        yield pygame.event.Event(pygame.MOUSEMOTION, pos=(300, 200), rel=(5, 5), buttons=(0, 0, 0))
        yield pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=1)

    def test_ct020_eventos_nao_geram_erro_nem_mudam_o_jogo(self):
        for evento in self._eventos():
            self.game.handle_event(evento)
        self.game.update(DT)
        self.game.draw(self.screen)
        self.assertIs(self.game.current_phase, self.phase)
        self.assertEqual(self.player.rect.center, CENTER)

    def test_ct020_teclas_sem_funcao_seguradas_nao_movem_o_jogador(self):
        self.hold(*self.TECLAS, frames=120)
        self.assertEqual(self.player.rect.center, CENTER)
