# RawFeed Regular

Fonte display geométrica de William C. Canin, criada a partir da identidade visual da organização RawFeed. O projeto inclui os contornos editáveis, duas referências e uma demonstração no navegador. [RawFeed](https://rawfeed.github.io/)

## Instalar e usar

Abra o TTF ou OTF de `dist/` no gerenciador de fontes do sistema e instale apenas um deles. Selecione **RawFeed Regular** no aplicativo. Para web, copie `rawfeed.css` e a pasta `dist/`. O CSS carrega WOFF2 e tem WOFF como alternativa.

```css
.logotipo { font-family: RawFeed, sans-serif; font-kerning: normal; }
.monograma { font-feature-settings: "dlig" 1; }
.ponto { color: #a64034; }
```

Escreva `RAWFeed.` para compor o logotipo. Para colorir o ponto separadamente, envolva somente o ponto em um elemento inline. O monograma é a ligadura discricionária de `RF` e aceita o mesmo ponto. Abra `index.html` para a demonstração ou `specimen.svg` para uma prova independente.

## Editar e compilar

O mestre em `source/RawFeed-Regular.ufo` contém os desenhos e recursos OpenType. Abra-o em um editor de UFO e preserve a família e o estilo. Novos pesos podem usar outros mestres. Para reconstruir os contornos iniciais, `source/drawing.txt` contém os desenhos em uma grade de coordenadas, `source/design.json` contém as posições no logotipo e `draw.py` gera os compostos e as marcas. As referências permanecem byte a byte iguais aos arquivos fornecidos.

Use Python 3, FontTools 4.69.1, GEOS para unir contornos ao regenerar o mestre e os utilitários WOFF2 1.0.3. A prova SVG e a validação usam Pillow com FreeType e libraqm e NumPy.

```sh
python3 -m pip install -r requirements.txt
python3 build.py --from-ufo
python3 make_specimen.py
python3 validate.py
```

Para regenerar o mestre a partir dos desenhos, execute `python3 draw.py` seguido de `python3 build.py`. Esse fluxo regrava o UFO. O build a partir do UFO atualiza os formatos de distribuição, os recursos e os SVGs individuais. O algoritmo de compilação usa uma ordem fixa e timestamps explícitos.

## Fidelidade e cobertura

A altura e a posição do F foram mantidas a partir do wordmark. O topo do R fica a 676 unidades e o do e a cerca de 463 unidades. O espaçamento do logotipo inclui aproximações ópticas entre A e W, W e F e F e e. A barra elevada do F permanece separada. O ponto quadrado de 151 unidades tem área próxima à do ponto ligeiramente retangular do PNG. A ligadura usa o RF compacto dos SVGs do HTML. Na demonstração, o encaixe muda para a geometria expandida quando o F começa a deslizar.

A cobertura inclui ASCII imprimível, a faixa U+00A0–U+017F, marcas combinantes usadas pelos acentos e símbolos adicionais. Os glifos são contornos vetoriais. O kerning e a posição das marcas usam GPOS e a ligadura usa GSUB. A família foi desenhada para usos de destaque e não recebeu hinting manual.

A licença de distribuição é reservada ao proprietário.

## Validação desta versão

O script de validação confirmou os quatro formatos, as tabelas de composição, a cobertura Unicode, a ativação de `dlig` e a igualdade de hashes entre builds consecutivos a partir do UFO. A silhueta de `RAWFeed.` coincidiu em 98,71% com a do PNG, após normalizar escala e linha de base e excluir o ponto quadrado da comparação.
