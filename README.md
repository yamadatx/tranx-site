# Tranx

Site da Tranx (tecnologia, IA e impacto social), publicado em https://tranx.com.br pelo GitHub Pages.

- `/` página inicial da Tranx
- `/calculadoras/` portal de calculadoras trabalhistas e financeiras
- `/osc/` Tranx Social, consultoria voluntária para OSCs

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
