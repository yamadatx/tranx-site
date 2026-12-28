# Tranx

Site da Tranx (tecnologia, IA e impacto social), publicado em https://tranx.com.br pelo GitHub Pages.

- `/` página inicial da Tranx
- `/calculadoras/` portal de calculadoras trabalhistas e financeiras
- `/osc/` Tranx Social, guias informativos para OSCs

Os endereços antigos das calculadoras (ex.: `/rescisao/`) redirecionam para `/calculadoras/...`.

## Estrutura

- `assets/calc.js`: toda a lógica dos cálculos. As tabelas de INSS e IR ficam no objeto `TAB`, no topo do arquivo. Atualize-o todo mês de janeiro.
- `assets/style.css`: visual do site.
- `_gerador/gerar.py`: gera as páginas HTML (textos, SEO, sitemap). Depois de editar, rode:

  ```
  python3 _gerador/gerar.py .
  ```

  Pastas que começam com `_` não são publicadas pelo GitHub Pages.

## Backup do site anterior

O site de consultoria anterior está salvo na branch `backup-site-consultoria`.

## Onde colar os códigos do Google

Em `_gerador/gerar.py`, na função `head()`, há comentários marcando onde entram o Google Analytics e o AdSense. Cole os códigos ali e gere as páginas de novo.

## Revisão automática pelo Gemini

Todo PR recebe um comentário do Gemini (workflow `.github/workflows/revisao-gemini.yml`), que audita
o código e a matemática das calculadoras. O Claude responde e corrige cada ponto antes do merge.

- Precisa do segredo `GEMINI_API_KEY` em Settings > Secrets and variables > Actions (plano gratuito da API do Gemini).
- Modelo: `gemini-flash-latest`, com `gemini-flash-lite-latest` de reserva. Para trocar, crie a variável `GEMINI_MODEL` na mesma tela (aba Variables).
- Para revisar um PR de novo: Actions > Revisão Gemini > Run workflow, informando o número do PR.

## Aviso automático ao Bing

A cada atualização da `main`, o workflow `.github/workflows/avisar-indexnow.yml` espera a publicação e avisa o Bing, pelo IndexNow, quais páginas do sitemap mudaram. Páginas com `noindex` não são enviadas.

- O arquivo `.txt` com nome de 32 letras e números na raiz é a chave pública do IndexNow. Não apague.
- Para avisar todas as páginas de novo: Actions > Avisar o Bing (IndexNow) > Run workflow.

## Coleta semanal dos indicadores

A coleta não roda neste repositório. Um script do Google Apps Script, na conta do responsável pelo site, lê o Analytics e o Search Console toda segunda e salva o resultado em um arquivo privado do Google Drive.
