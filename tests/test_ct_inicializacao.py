"""CT-001 a CT-004 e CT-021 — inicialização, execução e encerramento do jogo.

[TC-1] CT-001  [TC-2] CT-002  [TC-3] CT-003  [TC-4] CT-004  [TC-19] CT-021
"""
import os
import tempfile
import unittest

import pygame

from config.settings import PLAYER_SPEED
from tests.helpers import CENTER, DT, ROOT, GameTestCase, run_main


class TestCT001IniciarJogo(GameTestCase):
    """CT-001 Iniciar o jogo pelo main.py (Alta / Functional)."""

    def test_ct001_main_py_abre_e_encerra_sem_erro(self):
        proc, _ = run_main(cwd=ROOT)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)

    def test_ct001_janela_800x600_com_fase_inicial(self):
        self.assertEqual(pygame.display.get_surface().get_size(), (800, 600))
        self.assertIsNotNone(self.game.current_phase)

    def test_ct001_primeiro_quadro_desenha_sem_erro(self):
        self.game.update(DT)
        self.game.draw(self.screen)
        pygame.display.flip()


class TestCT002EstadoInicial(GameTestCase):
    """CT-002 Posição e aparência iniciais do jogador (Alta / Functional)."""

    def test_ct002_jogador_centralizado(self):
        self.assertEqual(self.player.rect.center, CENTER)

    def test_ct002_jogador_32x32_parado(self):
        self.assertEqual(self.player.rect.size, (32, 32))
        self.assertEqual(self.player.velocity.length(), 0)
        self.assertEqual(self.player.speed, PLAYER_SPEED)

    def test_ct002_aparencia_verde_sobre_fundo_cinza(self):
        self.game.draw(self.screen)
        self.assertEqual(tuple(self.screen.get_at(CENTER))[:3], (0, 255, 0))
        self.assertEqual(tuple(self.screen.get_at((5, 5)))[:3], (50, 50, 50))

    def test_ct002_sem_teclas_o_jogador_nao_se_move(self):
        self.hold(frames=120)
        self.assertEqual(self.player.rect.center, CENTER)


class TestCT003ForaDaPastaRaiz(unittest.TestCase):
    """CT-003 Executar fora da pasta raiz (Baixa / Regression)."""

    def test_ct003_caminho_absoluto_a_partir_de_outra_pasta(self):
        with tempfile.TemporaryDirectory() as outra_pasta:
            proc, _ = run_main(cwd=outra_pasta, script=ROOT / "main.py")
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_ct003_caminho_relativo_a_partir_da_pasta_pai(self):
        script = os.path.relpath(ROOT / "main.py", ROOT.parent)
        proc, _ = run_main(cwd=ROOT.parent, script=script)
        self.assertEqual(proc.returncode, 0, proc.stderr)


class TestCT004SemPygame(unittest.TestCase):
    """CT-004 Execução sem pygame instalado (Baixa / Regression)."""

    def test_ct004_falha_com_erro_que_cita_o_pygame(self):
        proc, _ = run_main(cwd=ROOT, block_pygame=True, quit_after=0.2)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("pygame", proc.stderr.lower())

    def test_ct004_nao_abre_janela_nem_trava(self):
        # Se o jogo abrisse a janela e ficasse rodando, run_main estouraria
        # o timeout; aqui ele deve terminar quase imediatamente.
        _, segundos = run_main(cwd=ROOT, block_pygame=True, quit_after=0.2)
        self.assertLess(segundos, 10)


class TestCT021FecharJanela(GameTestCase):
    """CT-021 Fechar a janela pelo botão X (Alta / Functional).

    O botão X e o Alt+F4 geram o mesmo evento pygame.QUIT.
    """

    def test_ct021_evento_quit_encerra_o_processo_com_codigo_0(self):
        proc, segundos = run_main(cwd=ROOT, quit_after=1.0)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertLess(segundos, 15)

    def test_ct021_tratar_quit_nao_gera_excecao_na_fase(self):
        self.game.handle_event(pygame.event.Event(pygame.QUIT))
