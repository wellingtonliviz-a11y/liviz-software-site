"""Testes do site: páginas, segmentos, Google (sitemap, robots, dados estruturados) e medição. Rodar: python teste_site.py"""
import importlib, json, os, re, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
for k in ("GTM_ID", "GA4_ID", "META_PIXEL_ID", "GOOGLE_SITE_VERIFICATION", "SITE_URL"):
    os.environ.pop(k, None)
import app as site  # noqa: E402


def carregar(**env):
    """Recarrega o app com as variáveis de ambiente dadas (como no Render)."""
    for k in ("GTM_ID", "GA4_ID", "META_PIXEL_ID", "GOOGLE_SITE_VERIFICATION"):
        os.environ.pop(k, None)
    os.environ.update(env)
    mod = importlib.reload(site)
    mod.app.config["TESTING"] = True
    return mod


class SiteTest(unittest.TestCase):
    def setUp(self):
        self.s = carregar()
        self.c = self.s.app.test_client()

    def get(self, url, code=200):
        r = self.c.get(url)
        self.assertEqual(r.status_code, code, url)
        return r.get_data(as_text=True)

    def test_paginas_principais(self):
        for url in ["/", "/sistemas", "/projetos", "/contato", "/privacidade", "/projetos/consulmed"]:
            html = self.get(url)
            self.assertIn('<link rel="canonical" href="https://www.livizsoftware.com.br', html)
            self.assertIn('og:image', html)
            self.assertIn('"@type": "Organization"', html)

    def test_inicio_fala_da_area_medica(self):
        html = self.get("/")
        self.assertIn("Software pensado para o <span>seu negócio.</span>", html)   # topo original, com o logo e o efeito
        self.assertIn('class="hero-orb"', html)
        self.assertLess(html.index('class="hero-orb"'), html.index('id="saude"'))      # a área da saúde vem logo depois
        self.assertIn("/sistema-de-faturamento-medico", html)
        self.assertLess(html.index("consulmed-logo"), html.index("gaucha-lanches-logo"))   # Consulmed primeiro

    def test_uma_pagina_por_segmento(self):
        self.assertEqual(len(self.s.SEGS), 24)
        for seg in self.s.SEGS:
            html = self.get("/" + seg["slug"])
            self.assertIn(f"<title>{seg['title']}</title>", html.replace("&amp;", "&"))
            self.assertIn('"@type": "SoftwareApplication"', html)
            self.assertIn(f'data-segmento="{seg["slug"]}"', html)
            self.assertIn("wa.me/", html)

    def test_faturamento_medico_completo(self):
        html = self.get("/sistema-de-faturamento-medico")
        for txt in ["Glosas e recursos", "Repasse dos hospitais", "Fechamento mensal", "Portal com a sua marca", "SEGURANÇA E LGPD",
                    "A Consulmed usa no dia a dia", '"@type": "FAQPage"', "Como funciona"]:
            self.assertIn(txt, html)
        self.assertNotIn("TISS", html)   # o sistema não gera XML TISS: o site não promete

    def test_barbearia_e_hotel_pet_fora_da_saude(self):
        cats = {s["num"]: s["cat"] for s in self.s.SYSTEMS}
        self.assertEqual(cats["14"], "beleza_pet"); self.assertEqual(cats["25"], "beleza_pet"); self.assertEqual(cats["01"], "saude")

    def test_sitemap_e_robots(self):
        xml = self.get("/sitemap.xml")
        locs = re.findall(r"<loc>([^<]+)</loc>", xml)
        self.assertIn("https://www.livizsoftware.com.br/sistema-de-faturamento-medico", locs)
        self.assertEqual(len([u for u in locs if "/sistema-" in u]), 24)
        self.assertEqual(len(locs), len(set(locs)))
        for u in locs:
            self.get(u.replace("https://www.livizsoftware.com.br", "") or "/")
        robots = self.get("/robots.txt")
        self.assertIn("Sitemap: https://www.livizsoftware.com.br/sitemap.xml", robots)

    def test_404(self):
        self.assertIn("Esta página não existe", self.get("/nao-existe", 404))
        self.get("/projetos/nao-existe", 404)

    def test_medicao_desligada_sem_variaveis(self):
        html = self.get("/")
        for txt in ["googletagmanager.com/gtm.js", "gtag/js", "fbevents.js", "google-site-verification"]:
            self.assertNotIn(txt, html)
        self.assertIn("whatsapp_click", html)     # o evento fica pronto mesmo sem as ferramentas

    def test_medicao_ligada_pelas_variaveis(self):
        s = carregar(GTM_ID="GTM-TESTE1", GA4_ID="G-TESTE2", META_PIXEL_ID="1234567890", GOOGLE_SITE_VERIFICATION="abc123")
        html = s.app.test_client().get("/sistema-de-faturamento-medico").get_data(as_text=True)
        self.assertIn('"GTM-TESTE1"', html); self.assertIn("ns.html?id=GTM-TESTE1", html)
        self.assertIn("gtag/js?id=G-TESTE2", html)
        self.assertIn("fbq('init',\"1234567890\")", html)
        self.assertIn('<meta name="google-site-verification" content="abc123">', html)

    def test_catalogo_de_modelos_de_site(self):
        html = self.get("/modelos-de-site")
        for m in self.s.SITE_MODELS:
            self.assertIn(f'/modelos-de-site/{m["slug"]}"', html)
            self.assertIn(m["thumb"], html)
            self.assertEqual(self.c.get("/static/" + m["thumb"]).status_code, 200)
        self.assertIn("catalogo-lancamento-imobiliario", html)       # o clique em "Quero este site" é identificado
        self.assertIn("/modelos-de-site", self.get("/"))              # link "Sites" no menu

    def test_modelos_abrem_e_ficam_fora_do_google(self):
        for slug, txt in [("lancamento-imobiliario", "Escolha o andar."), ("clinica", "Consulta marcada em minutos."),
                          ("oficina", "Onde o seu carro está reclamando?"), ("odontologia", "Conheça o consultório antes de sentar na cadeira."),
                          ("pet-shop", "Monte o banho do seu pet"), ("barbearia", "Seu horário, sem esperar na cadeira."),
                          ("estetica-automotiva", "Passe o dedo e lave.")]:
            html = self.get("/modelos-de-site/" + slug)
            self.assertIn(txt, html)
            self.assertIn('<meta name="robots" content="noindex">', html)   # negócio fictício: não indexar
            self.assertIn("Quero este site", html); self.assertIn("wa.me/", html)
            self.assertIn("dados de exemplo", html)
        self.assertEqual(len(self.s.SITE_MODELS), 7)

    def test_modelos_tem_a_assinatura_liviz_no_rodape(self):
        for m in self.s.SITE_MODELS:
            html = self.get("/modelos-de-site/" + m["slug"])
            self.assertIn('class="lvz-assina"', html, m["slug"])
            self.assertIn("Desenvolvido por LIVIZ SOFTWARE", html)
        self.assertIn("img/liviz-footer-light.webp", self.get("/modelos-de-site/lancamento-imobiliario"))   # fundo escuro: arte clara
        self.assertIn("img/liviz-footer.webp", self.get("/modelos-de-site/clinica"))
        for arte in ("liviz-footer.webp", "liviz-footer-light.webp"):
            self.assertEqual(self.c.get("/static/img/" + arte).status_code, 200)

    def test_modelos_novos_abrem_o_whatsapp_da_liviz(self):
        for slug in ("oficina", "odontologia", "pet-shop", "barbearia", "estetica-automotiva"):
            self.assertIn("modelo-" + slug, self.get("/modelos-de-site/" + slug))   # clique medido com o segmento do modelo

    def test_planta_3d_404_e_sitemap_dos_modelos(self):
        self.assertIn("planta3d.js", self.get("/modelos-de-site/lancamento-imobiliario"))
        self.assertIn("Planta3D", self.get("/static/modelos/planta3d.js"))
        self.get("/modelos-de-site/nao-existe", 404)
        locs = re.findall(r"<loc>([^<]+)</loc>", self.get("/sitemap.xml"))
        self.assertIn("https://www.livizsoftware.com.br/modelos-de-site", locs)
        self.assertFalse([u for u in locs if "/modelos-de-site/" in u])

    def test_dados_estruturados_sao_json_valido(self):
        for url in ["/", "/sistema-de-faturamento-medico", "/sistema-para-pizzaria"]:
            for bloco in re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.get(url), re.S):
                json.loads(bloco)


if __name__ == "__main__":
    unittest.main()
