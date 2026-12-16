# Bitcoin Signaal

Een statische Nederlandse GitHub Pages-website met dagelijks één openbaar vastgelegde BTC/USD-richtinghypothese, gemaakt door OpenAI met actuele webzoekopdrachten en koersdata van Coinbase Exchange. Geen beleggingsadvies.

## Eenmalige configuratie
1. Ga naar **Settings → Secrets and variables → Actions → New repository secret** en voeg `OPENAI_API_KEY` toe. Gebruik een OpenAI API-project met facturering en bij voorkeur een eigen beperkte sleutel. Een ChatGPT-abonnement omvat de API niet.
2. Ga naar **Settings → Pages → Build and deployment → Source** en kies **GitHub Actions**.
3. Bij **Actions → Bitcoin · dagelijkse voorspelling → Run workflow** kun je de lege site publiceren (vink de optie forecast uit). De nachtelijke workflow start automatisch op 00:17 UTC.
4. De website is na geslaagde publicatie beschikbaar op https://fkonl.github.io/bitcoin-voorspelling/.

De standaard API-modelnaam is `gpt-6.2-sol`. Je kunt via **Settings → Secrets and variables → Actions → Variables** een repositoryvariable `OPENAI_MODEL` instellen op een ander Responses-model dat web search en lage reasoning effort ondersteunt. De workflow maakt maximaal één voorspelling per UTC-dag, maximaal vijf zoektoolcalls per analyse. API-kosten zijn variabel en worden buiten GitHub gefactureerd. Stel een passend budget in bij OpenAI.

## Methodiek
- Geen invulling met terugwerkende kracht. Normaal zijn nieuwe voorspellingen alleen mogelijk tussen 00:00 en 06:00 UTC; bij een expliciete handmatige start (workflow-input `allow_late` of een push met commitmarkering `[forecast-now]`) kan dit tot 23:00 UTC. Een kortere looptijd wordt zichtbaar gemarkeerd; de taak start normaliter om 00:17 UTC (01:17 Nederlandse winter / 02:17 zomer).
- De modelanalyse combineert actuele zoekresultaten met recente BTC/USD-koersinformatie. Een voorspelling is alleen geldig als de zoektool is gebruikt en er controleerbare bronlinks zijn.
- Direct na het modelantwoord wordt de laatst getrade Coinbase BTC/USD-spotkoers opgehaald. Dit is de referentie; de eindkoers is de close van diezelfde UTC-dag op Coinbase. Daardoor tellen bewegingen vóór de vastlegging niet mee.
- Eerdere openstaande voorspellingen worden bij iedere update afgehandeld met afgesloten dagcandles. Een gelijke koers telt niet mee in de richtingscore; gemiste metingen worden later opnieuw geprobeerd. Juiste / (juiste + onjuiste) voorspellingen; het aantal metingen en een always-up benchmark staan op de site.
- De meetperiode start bij vastlegging, niet bij daadwerkelijke GitHub Pages-publicatie. Publicatie kan later zijn; dit is geen gesimuleerde handelsstrategie.
- Het openbare bestand `site/data.json` wordt versiebeheerd. De workflow overschrijft eerder vastgelegde analyses of beoordeelde resultaten niet.
- Bij een mislukte API-aanroep verschijnt geen kunstmatige voorspelling; een rode melding kan op de Actions-run zichtbaar zijn. GitHub kan nachtelijke runs vertragen of inactieve geplande workflows uitschakelen.

## Draai lokaal
```bash
python -m unittest discover -s tests -v
python -m http.server 8000 --directory site
```
Open http://localhost:8000. De initiële data is leeg opdat nooit testvoorspellingen als echte resultaten worden getoond.

## Bronnen en documentatie
- [OpenAI Responses API Web search](https://developers.openai.com/api/docs/guides/tools-web-search)
- [Coinbase Exchange – candles](https://docs.cdp.coinbase.com/api-reference/exchange-api/rest-api/products/get-product-candles)
- [Coinbase Exchange – ticker](https://docs.cdp.coinbase.com/api-reference/exchange-api/rest-api/products/get-product-ticker)
- [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
