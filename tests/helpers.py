# python -m unittest discover -s tests -t . -v
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path
from unittest import mock


os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

def _achar_projeto():

    env = os.environ.get("REFLECT_WITH_THIS_DIR")
    candidatos = [Path(env)] if env else []
    base = Path(__file__).resolve().parent.parent.parent
    candidatos += [base / "reflect-with-this", base / "reflect-with-this"]
    for c in candidatos:
        if (c / "main.py").is_file():
            return c.resolve()
    raise RuntimeError(
        "Pasta do jogo não encontrada. Coloque-a ao lado da pasta de testes "
        "(reflect-with-this-main) ou defina REFLECT_WITH_THIS_DIR."
    )


ROOT = _achar_projeto()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pygame  # noqa: E402

from config.settings import PLAYER_SPEED, SCREEN_HEIGHT, SCREEN_WIDTH  # noqa: E402
from core.game import Game  # noqa: E402

DT = 1 / 60  # passo de tempo de um quadro a 60 FPS
CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

LEFT, RIGHT, UP, DOWN = pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN
A, D, W, S = pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s


class FakeKeys:
    """Imita o retorno de pygame.key.get_pressed() para as teclas informadas."""

    def __init__(self, *pressed):
        self._pressed = set(pressed)

    def __getitem__(self, key):
        return key in self._pressed


class GameTestCase(unittest.TestCase):
    """Cria um Game real (Phase1 + Player) para cada teste."""

    def setUp(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.game = Game(self.screen)
        self.phase = self.game.current_phase
        self.player = self.phase.player

    def tearDown(self):
        pygame.quit()

    # -- ações de jogo -------------------------------------------------
    def hold(self, *keys, frames=60, dt=DT, on_frame=None):
        """Segura as teclas por `frames` quadros passando por Game.update."""
        with mock.patch("pygame.key.get_pressed", return_value=FakeKeys(*keys)):
            for _ in range(frames):
                self.game.update(dt)
                if on_frame:
                    on_frame()

    def reset_player(self, center=CENTER):
        self.player.rect.center = center
        self.player.velocity.update(0, 0)

    def distance_moved(self, *keys, frames=60, dt=DT):
        """Segura as teclas a partir do centro e devolve (dx, dy)."""
        self.reset_player()
        x0, y0 = self.player.rect.center
        self.hold(*keys, frames=frames, dt=dt)
        x1, y1 = self.player.rect.center
        return x1 - x0, y1 - y0

    def assertInsideScreen(self, msg=None):
        r = self.player.rect
        self.assertGreaterEqual(r.left, 0, msg)
        self.assertGreaterEqual(r.top, 0, msg)
        self.assertLessEqual(r.right, SCREEN_WIDTH, msg)
        self.assertLessEqual(r.bottom, SCREEN_HEIGHT, msg)

_SITECUSTOMIZE = """
import sys, threading, time
if {block_pygame!r}:
    sys.modules["pygame"] = None  # simula pygame não instalado

def _fechar_janela():
    time.sleep({quit_after!r})
    try:
        import pygame
        for _ in range(50):
            try:
                pygame.event.post(pygame.event.Event(pygame.QUIT))
                return
            except Exception:
                time.sleep(0.1)
    except Exception:
        pass

threading.Thread(target=_fechar_janela, daemon=True).start()
"""


def run_main(cwd, script=None, quit_after=1.5, block_pygame=False, timeout=30):
    """Executa `python main.py` de verdade e fecha a janela (evento QUIT,
    o mesmo do botão X) depois de `quit_after` segundos.

    Retorna (CompletedProcess, segundos_ate_encerrar).
    """
    script = Path(script or ROOT / "main.py")
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "sitecustomize.py").write_text(
            _SITECUSTOMIZE.format(block_pygame=block_pygame, quit_after=quit_after)
        )
        env = dict(os.environ)
        env["PYTHONPATH"] = os.pathsep.join(
            [tmp] + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else [])
        )
        t0 = time.perf_counter()
        proc = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(cwd),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return proc, time.perf_counter() - t0


_FPS_SCRIPT = textwrap.dedent(
    """
    import json, sys, time
    sys.path.insert(0, {root!r})
    import pygame
    from core.game import Game
    pygame.init()
    game = Game(pygame.display.set_mode((800, 600)))
    dts = []
    original = game.update
    def update(dt):
        dts.append(dt)
        original(dt)
    game.update = update
    pygame.time.set_timer(pygame.QUIT, {duration_ms}, loops=1)
    t0 = time.perf_counter()
    try:
        game.run()
    except SystemExit:
        pass
    print(json.dumps({{"frames": len(dts), "elapsed": time.perf_counter() - t0,
                       "max_dt": max(dts)}}))
    """
)


def measure_fps(duration_ms=3000, timeout=30):
    """Roda Game.run() de verdade por alguns segundos e mede os quadros."""
    env = dict(os.environ)
    proc = subprocess.run(
        [sys.executable, "-c",
         _FPS_SCRIPT.format(root=str(ROOT), duration_ms=duration_ms)],
        cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=timeout,
    )
    if proc.returncode != 0:
        raise AssertionError(proc.stderr)
    return json.loads(proc.stdout.strip().splitlines()[-1])
