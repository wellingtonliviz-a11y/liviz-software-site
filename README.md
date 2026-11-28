# Liviz Software — Site V3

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

## Rodar localmente
```bash
pip install -r requirements.txt
python app.py
```

Acesse: http://127.0.0.1:5000

## Próximas etapas
- Ativar o e-mail contato@livizsoftware.com.br após validação do domínio.
- Publicar e apontar livizsoftware.com.br para a hospedagem.

## SEO e mensuração (Raio-X AIVO)
- `/sitemap.xml` e `/robots.txt` gerados automaticamente (home, sistemas, clientes e uma página por segmento).
- Página por segmento em `/sistemas/<slug>` (ex.: `/sistemas/hamburgueria`, `/sistemas/pizzaria`). O texto vem de `segmentos.json`; segmentos sem texto lá usam o de `sistemas.json`.
- Title, description, canonical, Open Graph e dados estruturados (schema.org) em todas as páginas.
- Eventos: clique no WhatsApp (`generate_lead` / Meta `Contact`), demonstração aberta (`view_demo` / `ViewContent`) e formulário enviado (`form_submit` / `Lead`).

Variáveis de ambiente na hospedagem (sem elas nenhuma tag é carregada):

| Variável | Onde pegar |
|---|---|
| `GTM_ID` | Google Tag Manager (GTM-XXXXXXX) |
| `GA4_ID` | Google Analytics 4 (G-XXXXXXXXXX). Use GA4 direto **ou** dentro do GTM, não os dois. |
| `META_PIXEL_ID` | Gerenciador de Eventos da Meta |
| `META_CAPI_TOKEN` | Gerenciador de Eventos → Configurações → API de Conversões → Gerar token |
| `META_TEST_EVENT_CODE` | Opcional, só para testar eventos |
| `GOOGLE_SITE_VERIFICATION` | Search Console → verificação por tag HTML (só o valor de `content`) |
| `SITE_URL` | Padrão `https://livizsoftware.com.br` |
