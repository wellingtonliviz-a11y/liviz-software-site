# Liviz Software — Site V4

Site institucional/comercial em Flask.

## Atualizações V3
- Hero comercial revisado.
- Novo efeito visual na tela inicial: aro luminoso animado + órbitas, sem girar o logo.
- Tela de abertura suave mantida apenas na entrada/reload.
- CTA de orçamento via WhatsApp.
- WhatsApp: (11) 92720-6740.
- E-mail profissional preparado: contato@livizsoftware.com.br (aguardando conclusão da configuração DNS/Locaweb).
- Clientes ativos: Gaúcha Lanches, Bruma's Pizzaria, Brisa Burguer's, Consulmed, A.M. Imóveis e Ohana Restaurantes (dados em `CLIENTS`, app.py).
- Modelos prontos: 24 sistemas do catálogo em `sistemas.json`, com carrossel e filtro por segmento; página /sistemas.
- Seção Sobre e posicionamento comercial.
- Formulário prepara a mensagem e encaminha a conversa para WhatsApp (não depende do e-mail estar ativo).
- Layout responsivo.

## Atualizações V4 (Raio-X AIVO, foco na área médica)
- Página inicial com a área médica na frente: faturamento médico, clínica odontológica e veterinária.
- Uma página por modelo pronto (24), com título e descrição próprios para o Google: `/sistema-de-faturamento-medico`,
  `/sistema-para-pizzaria`... Textos em `segmentos.py` (os da saúde são escritos à mão; os demais vêm de `sistemas.json`).
- `/sitemap.xml`, `/robots.txt`, página 404, `/privacidade`, aviso de cookies, prévia do link (`static/img/og-liviz.png`)
  e dados estruturados (empresa, sistema e perguntas frequentes).
- Medição pronta: todo clique no WhatsApp vira evento (`whatsapp_click` no GTM, `generate_lead` no GA4, `Contact` na Meta),
  com a página e o segmento de onde veio. Formulário de contato: `form_lead` / `Lead`.

## Atualizações V5 (modelos de site e assinatura)
- 5 novos modelos em `/modelos-de-site`, cada um com um efeito que prende o cliente e a mensagem pronta para o WhatsApp:
  oficina mecânica (carro interativo por sintoma + revisão por km), clínica odontológica (galeria do consultório + tratamento em etapas),
  pet shop (monte o banho com valor na hora), barbearia (agenda com horários livres) e estética automotiva (lave o carro com o dedo).
  Total: 7 modelos (`SITE_MODELS`, app.py). Novo modelo: template em `templates/modelos/`, miniatura 1200x750 em `static/modelos/`
  e acrescentar também em `MODELOS` no `modulo_sites.py` do Liviz Gestão (tela Sites do Control).
- Assinatura "Desenvolvido por Liviz Software" (mesma arte dos sistemas) no rodapé de todos os modelos: `templates/modelos/_assinatura.html`.
  Em rodapé escuro, `{% set assinatura_escura = true %}` antes do include usa a arte clara.

## Medição e Google (Render > Environment)
| Variável | Onde pegar | Exemplo |
|---|---|---|
| `GTM_ID` | Google Tag Manager > contêiner | `GTM-ABC1234` |
| `GA4_ID` | Google Analytics > Administrador > Fluxos de dados | `G-ABC123XYZ` |
| `META_PIXEL_ID` | Meta > Gerenciador de Eventos > Pixel | `123456789012345` |
| `GOOGLE_SITE_VERIFICATION` | Search Console > Verificação por tag HTML (só o código do `content`) | `abcDEF123...` |
| `SITE_URL` | endereço oficial (padrão `https://www.livizsoftware.com.br`) | |

Vazia = a ferramenta não carrega. Se usar o GA4 dentro do GTM, deixe `GA4_ID` vazio para não contar duas vezes.
Depois de verificar no Search Console, envie `https://www.livizsoftware.com.br/sitemap.xml` em Sitemaps.

## Testes
```bash
python teste_site.py
```

## Rodar localmente
```bash
pip install -r requirements.txt
python app.py
```

Acesse: http://127.0.0.1:5000

## Próximas etapas
- Ativar o e-mail contato@livizsoftware.com.br após validação do domínio.
- Publicar e apontar livizsoftware.com.br para a hospedagem.


## Aviso no celular (ntfy)
- `NTFY_TOPIC`: tópico do app ntfy. Com ele, chega aviso a cada visita nova, a cada clique no WhatsApp e a cada formulário enviado.
- `NTFY_VISITAS=0` desliga só o aviso de visita.
- Para não receber aviso das suas próprias visitas, abra uma vez `https://www.livizsoftware.com.br/?eu=1` em cada aparelho seu.
