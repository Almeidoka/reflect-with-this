# Testes automatizados — Reflect With This

Implementação em Python do Plano de Testes do Testiny (*Plano de Testes — Reflect With This*, TR-3, 20 casos).
Usa só a biblioteca padrão (`unittest`) + pygame; o `pytest` também roda os mesmos testes.
Os testes rodam **sem abrir janela** (driver de vídeo `dummy` do SDL).

## Estrutura de pastas

```
pasta-qualquer/
├── reflect-with-this-main/        <- o jogo (sem testes)
└── reflect-with-this-testes/      <- esta pasta (tests/, TESTES.md)
```

Os testes encontram o jogo na pasta irmã `reflect-with-this-main`. Se o jogo estiver em outro lugar:
`REFLECT_WITH_THIS_DIR=/caminho/do/jogo` (Linux/Mac) ou `set REFLECT_WITH_THIS_DIR=C:\caminho\do\jogo` (Windows).

## Como rodar (a partir da pasta reflect-with-this-testes)

```bash
pip install pygame
python -m unittest discover -s tests -t . -v        # biblioteca padrão
# ou, se tiver pytest:
pytest -v --junitxml=resultados.xml
```

## Mapeamento Testiny → teste automatizado

| Testiny | Caso | Arquivo | Classe(s) |
|---|---|---|---|
| TC-1  | CT-001 Iniciar o jogo pelo main.py | test_ct_inicializacao.py | TestCT001IniciarJogo |
| TC-2  | CT-002 Posição e aparência iniciais | test_ct_inicializacao.py | TestCT002EstadoInicial |
| TC-3  | CT-003 Executar fora da pasta raiz | test_ct_inicializacao.py | TestCT003ForaDaPastaRaiz |
| TC-4  | CT-004 Execução sem pygame | test_ct_inicializacao.py | TestCT004SemPygame |
| TC-5  | CT-005 Mover para a esquerda | test_ct_movimento.py | TestCT005Esquerda |
| TC-6  | CT-006 Mover para a direita | test_ct_movimento.py | TestCT006Direita |
| TC-7  | "CT-006" Mover para cima (= CT-007) | test_ct_movimento.py | TestCT007Cima |
| TC-8  | "CT-006" Mover para baixo (= CT-008) | test_ct_movimento.py | TestCT008Baixo |
| TC-9  | CT-009 Diagonal normalizada | test_ct_movimento.py | TestCT009DiagonalNormalizada |
| TC-10 | CT-010 Teclas opostas | test_ct_movimento.py | TestCT010TeclasOpostas |
| TC-11 | CT-011 Seta + letra / opostas | test_ct_movimento.py | TestCT011TeclasEquivalentes |
| TC-12 | CT-012 Parada imediata | test_ct_movimento.py | TestCT012ParadaImediata |
| TC-13 | CT-013 Mudança rápida de direção | test_ct_movimento.py | TestCT013MudancaRapidaDeDirecao |
| TC-14 | CT-014 Bordas esquerda/direita | test_ct_bordas.py | TestCT014BordasEsquerdaDireita |
| TC-15 | CT-015 Bordas superior/inferior | test_ct_bordas.py | TestCT015BordasSuperiorInferior |
| TC-16 | CT-016 Cantos da tela | test_ct_bordas.py | TestCT016Cantos |
| TC-17 | CT-017 Deslizar ao longo da borda | test_ct_bordas.py | TestCT017DeslizarNaBorda |
| TC-18 | CT-018 60 FPS estável | test_ct_desempenho_entrada.py | TestCT018TaxaDeQuadros |
| TC-19 | CT-021 Fechar a janela (X) | test_ct_inicializacao.py | TestCT021FecharJanela |
| TC-20 | CT-020 Teclas e mouse sem função | test_ct_desempenho_entrada.py | TestCT020EntradasSemFuncao |

Extra (não está no plano): `TestSimetriaComDtReal` em test_ct_movimento.py.

## Como cada teste simula o jogo

- **Movimento/bordas:** cria o `Game` real, troca `pygame.key.get_pressed` por teclas falsas e chama `game.update(dt)` quadro a quadro (60 quadros = 1 s).
- **CT-001/003/004/021:** roda `python main.py` de verdade em um subprocesso e fecha a janela com o evento `QUIT` (o mesmo do botão X / Alt+F4).
- **CT-018:** roda `Game.run()` por 3 s e calcula quadros ÷ tempo.

## Limites da automação

- CT-001/002/018/021 também têm um lado visual/humano (a janela aparece de fato, o FPS "parece" estável). Os testes cobrem o comportamento verificável; mantenha a execução manual no Testiny se o professor exigir.
- CT-010 e CT-011: o plano não define o resultado esperado de teclas opostas. Hoje o código deixa **direita/baixo** vencerem (as linhas vêm por último em `Player.update`). Os testes exigem apenas ausência de erro, permanência na tela e resultado determinístico.
- No Testiny, TC-7 e TC-8 estão com o título "CT-006" repetido; vale corrigir para CT-007 e CT-008.
