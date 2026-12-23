# Dados

Arquivos trocados entre as partes do trabalho. Os formatos estão no `README.md` da raiz.

Os preços vêm do Yahoo Finance pela biblioteca `yfinance` e ficam fixos até `DATA_END`, definido na seção 0.4 do notebook, porque o histórico muda com o tempo e os dias marcados mudariam junto.

Os termos de uso do Yahoo Finance valem para esses dados, então os CSVs de preços (`prices_petr4.csv`, `benchmark_bvsp.csv` e `earnings_dates_petr4.csv`) não são versionados: o `.gitignore` os exclui. Cada execução do notebook baixa os dados de novo e cita a fonte na seção 10. O que o grupo compartilha é o resultado do modelo, `flagged_days.csv`, que é a referência dos dias marcados para as demais seções.

## Documentos da CVM

Os arquivos `corpus_documentos_cvm.jsonl`, `corpus_chunks_pequeno_500_100.jsonl` e `corpus_chunks_grande_1000_200.jsonl` vêm do conjunto IPE do [Portal de Dados Abertos da CVM](https://dados.cvm.gov.br/dataset/cia_aberta-doc-ipe). São um recorte dele: registros da Petrobras (código CVM 9512), das categorias Fato Relevante e Comunicado ao Mercado, até `DATA_END`.

Fonte: Comissão de Valores Mobiliários (CVM). A base é publicada sob a [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/), e esses três arquivos são distribuídos sob a mesma licença.
