from playwright.sync_api import sync_playwright
import pandas as pd
import time

def scraper_industrial_maps():
    termo = input("O que deseja buscar? (ex: Escolas em Caruaru): ")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        page = context.new_page()
        
        print(f"Buscando: {termo}...")
        page.goto(f"https://www.google.com.br/maps/search/{termo.replace(' ', '+')}")
        
        # --- LÓGICA DE ALTO ALCANCE (SCROLL ATÉ O FIM) ---
        print("Carregando todos os resultados possíveis (isso pode levar um tempo)...")
        
        # Seletor da coluna lateral que contém os resultados
        seletor_feed = 'div[role="feed"]'
        page.wait_for_selector(seletor_feed)
        
        last_count = 0
        while True:
            # Rola a barra lateral para baixo
            page.locator(seletor_feed).evaluate('el => el.scrollTop = el.scrollHeight')
            time.sleep(2) # Espera carregar novos itens
            
            # Conta quantos itens existem agora
            current_count = page.locator('a.hfpxzc').count()
            print(f"Itens carregados: {current_count}")
            
            if current_count == last_count:
                # Tenta mais uma vez para garantir que não é apenas lentidão
                time.sleep(2)
                if current_count == last_count:
                    print("Fim da lista alcançado.")
                    break
            last_count = current_count

        # --- EXTRAÇÃO DETALHADA ---
        links = page.locator('a.hfpxzc').all()
        dados_finais = []

        print(f"Iniciando extração detalhada de {len(links)} locais...")

        for i, link in enumerate(links):
            try:
                link.click()
                time.sleep(2.0) # Ajuste se sua internet for lenta

                # Seletores estáveis do Google Maps
                nome = page.locator('h1.DUwDvf').inner_text() if page.locator('h1.DUwDvf').is_visible() else "N/A"
                endereco = page.locator('button[data-item-id="address"]').inner_text() if page.locator('button[data-item-id="address"]').is_visible() else "N/A"
                site = page.locator('a[data-item-id="authority"]').get_attribute('href') if page.locator('a[data-item-id="authority"]').is_visible() else "N/A"
                telefone = page.locator('button[data-item-id^="phone:tel:"]').inner_text() if page.locator('button[data-item-id^="phone:tel:"]').is_visible() else "N/A"
                nota = page.locator('div.F7uCUc').inner_text() if page.locator('div.F7uCUc').is_visible() else "Sem nota"

                dados_finais.append({
                    "Nome": nome,
                    "Telefone": telefone,
                    "Site": site,
                    "Endereço": endereco,
                    "Nota": nota,
                    "Link Maps": page.url
                })
                print(f"[{i+1}/{len(links)}] Extraído: {nome}")

            except Exception as e:
                print(f"Erro no item {i}: {e}")
                continue

        # --- SALVAR E FORMATAR ---
        if dados_finais:
            df = pd.DataFrame(dados_finais).drop_duplicates(subset=['Nome', 'Telefone'])
            arquivo = f"Lista_Completa_{termo.replace(' ', '_')}.xlsx"
            df.to_excel(arquivo, index=False)
            print(f"\n✅ SUCESSO! {len(df)} colégios salvos em {arquivo}")
        
        browser.close()

if __name__ == "__main__":
    scraper_industrial_maps()