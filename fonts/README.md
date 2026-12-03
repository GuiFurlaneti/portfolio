# Fontes locais do portfólio

O site não carrega fontes nem ícones de servidores externos: tudo sai desta pasta e é declarado no topo de `css/styles.css`. Isso tira o Google Fonts e o jsDelivr do caminho crítico de carregamento (PORTFOLIO-16B).

| Arquivo | Origem | Versão | Licença |
|---|---|---|---|
| `manrope-latin.woff2` | Google Fonts, subconjunto `latin` (`https://fonts.gstatic.com/s/manrope/v23/xn7gYHE41ni1AdIRggexSg.woff2`) | Manrope v23, variável 400–800 | SIL OFL 1.1 (`OFL-manrope.txt`) |
| `manrope-latin-ext.woff2` | Google Fonts, subconjunto `latin-ext` (`https://fonts.gstatic.com/s/manrope/v23/xn7gYHE41ni1AdIRggmxSuXd.woff2`) | Manrope v23, variável 400–800 | SIL OFL 1.1 |
| `bootstrap-icons-subset.woff2` | Gerado de `font/fonts/bootstrap-icons.woff2` do pacote npm `bootstrap-icons` | 1.10.5 | MIT (`LICENSE-bootstrap-icons.txt`) |
| `OFL-manrope.txt` | `https://raw.githubusercontent.com/google/fonts/main/ofl/manrope/OFL.txt` | — | Texto da licença |
| `LICENSE-bootstrap-icons.txt` | `LICENSE` do pacote npm `bootstrap-icons@1.10.5` (copiado pelo gerador) | — | Texto da licença |

Os arquivos da Manrope são os mesmos que o Google Fonts servia ao site, com os mesmos `unicode-range`, `font-weight: 400 800` e `font-display: swap`. O navegador só baixa o `latin-ext` se aparecer um caractere fora do `latin`, o que o conteúdo em português não usa. Só o `manrope-latin.woff2` recebe `<link rel="preload">` no `index.html`.

## Integridade (SHA-256)

```
8c2def024c1bf31aacf3624ae3c4d701269b4ec3dc765c04830839f0d36b2d9e  manrope-latin.woff2
2f7335119075b2079f1d882530bbc18728461612bf90743203d73a74a48f4d9b  manrope-latin-ext.woff2
f670d7f26b244bebf698ffe23be6093afcecb1f343caa44db5f3fa93da5d7f67  bootstrap-icons-subset.woff2
58172e0c0fac2cda8a37b348164bb55e44b0e69051e557e92b1d3f6910141f7b  OFL-manrope.txt
441e94e11f1946a9db107d7a53365bbf1c87c71d9dc08ddaa27f5469dab186c9  LICENSE-bootstrap-icons.txt
```

Para conferir: `sha256sum fonts/*.woff2` (Git Bash) ou `Get-FileHash fonts\*.woff2 -Algorithm SHA256` (PowerShell). Os `.woff2` são binários e têm o mesmo hash em qualquer máquina. Os hashes dos `.txt` valem para fim de linha LF (como estão no repositório): num checkout do Windows com `core.autocrlf=true` eles viram CRLF e o hash muda, sem alteração no texto.

Para o subconjunto de ícones, a verificação mais completa é `py ferramentas/icones/gerar_icones.py --verificar`. Ela refaz o arquivo a partir do pacote oficial e o compara byte a byte com o versionado.

**Detalhe técnico do subconjunto:** o `woff2` oficial registra `xMin=0` e `lsb=0` em glifos cujo desenho começa depois de x=0. O gerador preserva essas caixas (`recalcBBoxes=False`). Recalculá-las (o padrão do fontTools) desloca alguns ícones para a esquerda na renderização. Com as caixas preservadas, os 46 ícones renderizam pixel a pixel iguais aos da fonte completa, testado em 8 tamanhos e 2 densidades de tela.

O pacote `bootstrap-icons-1.10.5.tgz` é validado pelo gerador com o `dist.integrity` publicado no registro npm (`sha512-oSX26F37…YD0jQ==`). O CSS desse pacote é o mesmo que o site usava do jsDelivr (SRI `sha384-Ay26V7L8…uEcQQLDuhfN`).

## Ícones: como adicionar, regenerar e verificar

O subconjunto contém **só** os glifos das classes `bi-*` que aparecem em `index.html` e `js/*.js` (46 hoje). O bloco CSS correspondente fica em `css/styles.css`, entre os marcadores `/* ICONES:INICIO … */` e `/* ICONES:FIM */`, e **não deve ser editado à mão**.

Pré-requisito, uma vez só:

```
py -m pip install -r ferramentas/icones/requirements.txt
```

**Adicionar um ícone:**
1. Escolha o nome em https://icons.getbootstrap.com/ (precisa existir na versão 1.10.5).
2. Use a classe no HTML normalmente, por exemplo `<i class="bi bi-star" aria-hidden="true"></i>`.
3. Regenere o subconjunto:
   ```
   py ferramentas/icones/gerar_icones.py
   ```
   O script baixa o pacote oficial do registro npm, confere o sha512, gera `fonts/bootstrap-icons-subset.woff2`, reescreve o bloco de ícones do `styles.css` e copia a licença. Para trabalhar sem rede, passe um `.tgz` já baixado: `--pacote bootstrap-icons-1.10.5.tgz` (o sha512 é conferido do mesmo jeito).
4. Incremente `styles.css?v=` no `index.html` e confira o ícone no navegador.

**Remover um ícone:** tire a classe do HTML ou do JS e rode o mesmo comando.

**Verificar se está tudo em dia** (útil antes de um PR):

```
py ferramentas/icones/gerar_icones.py --verificar
```

O comando termina com erro se o `.woff2` ou o bloco do CSS não corresponderem às classes usadas. A geração é determinística: as mesmas classes produzem sempre o mesmo arquivo (SHA-256 acima).

**Trocar a versão do Bootstrap Icons:** atualize `VERSAO` e `SHA512_PACOTE` em `ferramentas/icones/gerar_icones.py` (o `dist.integrity` está em `https://registry.npmjs.org/bootstrap-icons/<versão>`), regenere e revise visualmente todos os ícones.

## Manrope: como atualizar

1. Abra `https://fonts.googleapis.com/css2?family=Manrope:wght@400..800&display=swap` num navegador atual e copie as URLs `woff2` dos blocos `latin` e `latin-ext`.
2. Baixe os dois arquivos para esta pasta com os mesmos nomes e atualize os `unicode-range` e o comentário de versão no topo de `css/styles.css`, se mudarem.
3. Atualize os SHA-256 desta página e confira a tipografia em todas as larguras e nos dois temas antes de publicar.

Os arquivos desta pasta são os únicos necessários em produção. A pasta `ferramentas/` é só de manutenção e o site não depende dela.
