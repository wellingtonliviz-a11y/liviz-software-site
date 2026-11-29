# Fotos reais nos modelos de site (feito em 29/11/2026)

Status: 33 fotos do Unsplash em `static/modelos/fotos/<modelo>/`, créditos em `static/modelos/fotos/CREDITOS.md`.
Odontologia: não havia par verdadeiro de antes/depois, então o comparador virou galeria do consultório.
Estética: a lama é um canvas por cima da foto e segue a lataria (usa o brilho da própria foto como máscara).

Pedido do Wellington (29/11/2026): nada de desenho genérico nos modelos de site. Usar **fotos reais**
(carro de verdade etc.) em todos os segmentos. Fonte escolhida: **Unsplash / Pexels** (uso comercial grátis).
Precisa de rede liberada para `images.unsplash.com` e `images.pexels.com` (Configurações > Capacidades).

Regras
- Baixar, conferir cada foto olhando e salvar em `static/modelos/fotos/<modelo>/` como `.webp` (largura máx. 1600, ~150 KB).
  Nada de link direto para o Unsplash (página não pode depender de site de terceiros).
- Anotar autor e link de cada foto em `static/modelos/fotos/CREDITOS.md`.
- Não usar fotos de clientes reais (Ricardo, Brisa...) nem imagens geradas por IA do Liviz Gestão.
- Sem rosto de pessoa famosa. Pessoas comuns de banco de imagem podem fazer papel de equipe fictícia.
- Refazer as miniaturas (1200x750) depois.

Por modelo
| Modelo | O que trocar | Fotos necessárias |
|---|---|---|
| Oficina (`oficina.html`) | Carro em SVG → **foto real de carro de lado**, com os 6 pontos posicionados em % sobre a foto | 1 carro de perfil (fundo limpo), 3-4 da oficina/mecânico trabalhando |
| Estética (`estetica.html`) | Carro em SVG → **foto real de carro brilhando**; a lama continua sendo desenhada por cima (canvas) e sai com o dedo | 1 carro de perfil brilhante, 2-3 de polimento/espuma/interior |
| Odontologia (`odontologia.html`) | Sorriso desenhado → **foto real de sorriso** e consultório. Antes/depois só com par verdadeiro de antes/depois; se não houver, trocar o comparador por galeria do consultório (não falsificar "antes" com filtro) | sorriso, consultório, dentista atendendo |
| Pet shop (`pet.html`) | Cachorrinho desenhado no seletor de porte → **foto real de cão** de cada porte; foto de banho/tosa no topo | 4 cães (pequeno, médio, grande, gigante), banho, tosa |
| Barbearia (`barbearia.html`) | Topo só com texto → **foto real da barbearia**; foto de cada barbeiro e dos cortes | interior, 3 barbeiros, 3-4 cortes |
