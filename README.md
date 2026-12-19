# Explicador de dias anômalos da PETR4

Trabalho em grupo da disciplina Arquitetura e Governança de Soluções de IA (pós-graduação, PUC Minas), com o Prof. Dr. Renan Santos Mendes.

Um modelo de ML (Isolation Forest, validação walk-forward) marca os dias em que a PETR4 se comportou de forma atípica. Um RAG sobre documentos da Petrobras busca o fato divulgado que explica o movimento e responde com a fonte citada. Quando não há evidência nos documentos, o sistema diz isso em vez de inventar uma causa. Não é recomendação de investimento.

## Integrantes

| Integrante | Seções |
|---|---|
| Paulo | 0, 1, 3 e 9: ambiente, caso de uso, ML com W&B, conclusão e integração |
| Marcus | 2 e 4: base de conhecimento, chunking, embeddings e cosseno |
| Rafael | 5 e 6: RAG básico, multi-query com RRF, chain LangChain e saída estruturada |
| Vinicius | 5 (agêntico), 7 e 8: avaliação, limites e riscos |

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `rag_anomalias_petr4.ipynb` | Notebook entregue. Montado por Paulo a partir das seções |
| `secoes/` | Um notebook de trabalho por pessoa. Evita conflito de merge em `.ipynb` |
| `data/` | Arquivos trocados entre as partes (ver abaixo) |
| `cache/` | Respostas do LLM guardadas em disco, para a tabela de avaliação ser reproduzível |
| `entrega/entrega.txt` | Texto enviado ao professor: nomes, tema e link do repositório |
| `tools/check_notebooks.py` | Verificação de chaves, dados pessoais, emojis e estrutura |

## Como executar no Colab

1. Abra o notebook no Colab (para o principal, `https://colab.research.google.com/github/aranha/rag-anomalias-petr4/blob/main/rag_anomalias_petr4.ipynb`).
2. Cadastre os Secrets do Colab: `PGL_REGISTRATION_NUMBER`, `PGL_PASSWORD` e `WANDB_API_KEY`. Sem o terceiro, o W&B roda em modo desativado.
3. Execute todas as células, na ordem.

O registro da matrícula no `pgl_auth` é feito uma única vez por aluno, fora do repositório, com `PGLAuthClient().register(...)` num notebook seu que não é salvo aqui.

## Contratos entre as partes

| Arquivo | Quem grava | Quem lê | Formato |
|---|---|---|---|
| `data/flagged_days.csv` | Paulo | Marcus, Rafael, Vinicius | colunas `date`, `score`, `log_return`, `relative_volume_20_days` |
| `data/corpus_chunks_<configuração>.jsonl` | Marcus | Rafael, Vinicius | uma linha por trecho, com `page_content` e `metadata` (`fonte`, `data`, `trecho_id`) |
| `retrieve(query, k) -> list[Document]` | Rafael | Vinicius | uma função por arquitetura, mesma assinatura |

Arquivos gerados no Colab não voltam sozinhos para o repositório: baixe pelo painel de arquivos e envie por branch e pull request. Os CSVs de preços da seção 3 não são versionados (ver `data/README.md`).

## Fluxo de trabalho

A `main` é protegida: ninguém envia commit direto. Toda mudança entra por um branch e um pull request, mesmo as do dono do repositório.

```bash
git clone https://github.com/aranha/rag-anomalias-petr4.git
cd rag-anomalias-petr4
git config core.hooksPath .githooks
```

O último comando liga o hook que bloqueia commits com chave, token, senha, matrícula, e-mail de login ou emoji. Cada pessoa edita só o próprio notebook em `secoes/`. Para cada mudança:

```bash
git switch main && git pull --ff-only
git switch -c seunome/assunto
# edite o seu notebook ou arquivo
python3 tools/check_notebooks.py
git add caminho/do/arquivo
git commit -m "Descrição curta do que mudou"
git push -u origin seunome/assunto
```

Depois do push, abra o pull request para a `main` pelo link que o `git push` imprime ou com `gh pr create`. O pull request não exige aprovação, mas avise o grupo antes de integrar. Depois de integrado, volte para a `main` e rode `git pull --ff-only`.

Para a entrega, `python3 tools/check_notebooks.py --final` também exige que não sobre nenhuma marca `A PREENCHER` nem célula de código sem texto antes.

## Regras do trabalho

- Nenhuma chave, token ou senha no repositório, nem nas saídas das células e nem no histórico do git. Se algo vazar, troque a credencial.
- Sem matrícula nem e-mail de login nos arquivos.
- Sem emojis.
- Uma célula de texto antes de cada célula de código, explicando o que ela faz.
- Saídas longas cortadas.
- Dados de terceiros com fonte citada e licença compatível.
