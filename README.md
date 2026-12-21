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

## Coleta semanal dos indicadores

O workflow `.github/workflows/indicadores.yml` lê o Analytics e o Search Console pelas APIs toda segunda, às 7h17 (Bahia).

- Precisa do segredo `GOOGLE_INDICADORES_JSON`: a chave de uma conta de serviço do Google com acesso só de leitura às duas ferramentas. Também aceita uma credencial OAuth do tipo `authorized_user`.
- O repositório é público, então o resultado é cifrado com `.github/indicadores-publica.pem` e guardado na branch `indicadores-cifrados`. Os números não aparecem nos logs.
- Cada execução refaz as últimas 6 semanas. Para rodar fora do horário: Actions > Indicadores semanais > Run workflow.
