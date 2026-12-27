# Análise do arquivo `lista_001.txt` (Fase 6)

Arquivo original: `public/tv/lista_001.txt` — **bloqueado para publicação** nesta migração por conter credenciais embutidas no caminho de todas as URLs de mídia detectadas. O original permanece intacto no projeto TV-VP e não foi copiado para este repositório.

## Integridade e estrutura

- Tamanho: **19.845.399 bytes**
- SHA-256: `411e1be7570fb0d944f5bb2888d3b10f139afadeb19cf643b17bc7a4618107c4`
- Linhas: **234.535** (LF, sem BOM, UTF-8 válido)
- Formato: M3U (`#EXTM3U`, `#EXTINF` e URL de mídia)
- Entradas `#EXTINF`: **78.178**
- URLs de mídia válidas: **78.178** (todas distintas; 0 duplicadas)
- Entradas inválidas: **0** (todas com título e URL)
- Classificação: **78.146 episódios**, **6 filmes**, **26 canais/rádios**
- Séries distintas: **3.167**
- Temporadas: **29 valores distintos**, intervalo **0–38** (7 episódios na temporada 0)
- Episódios com ano identificado no título: **513**
- Duplicatas de episódio (mesma série/ano/temporada/episódio): **0**
- Grupos (`group-title`) distintos: **25**

## Por que somente 6 filmes?

A classificação usa evidência do formato, sem inventar tipo:

1. Se o título casa com o padrão de episódio (`SxxExx` ou `NxNN`), a entrada é classificada como episódio de série.
2. Entre as entradas sem padrão de episódio, se o `group-title` normalizado contém `filme(s)`, `movie(s)` ou `cinema`, é classificada como filme.
3. As demais sem padrão de episódio são tratadas como canal/rádio.

Em `lista_001.txt`, existem **32 entradas sem padrão de episódio**:

- **26 canais/rádios** no grupo `RÁDIOS FM ✨` (25 nomes distintos; `RADIO Rock` aparece 2 vezes com URLs distintas e por isso permanece como 2 registros).
- **6 filmes** nos únicos grupos de filmes presentes:
  - `FILMES / AÇÃO ⚡` — 3 entradas
  - `FILMES / TERROR ⚠️` — 1 entrada
  - `FILMES / NACIONAIS ✅` — 1 entrada
  - `FILMES / DRAMA ♥️` — 1 entrada

Os títulos dos 6 filmes não possuem padrão de episódio nem ano no nome:

- `Braddock 2: O Início da Missão`
- `Braddock 3: O Resgate`
- `Braddock: O Super Comando`
- `Fenômenos Paranormais`
- `Qualquer Gato Vira-Lata`
- `Traumfrauen`

Logo, o total de 6 filmes é consequência do conteúdo real do arquivo: as demais 78.146 entradas são episódios de séries (incluindo séries em grupos de plataformas e animações), não filmes. Não há títulos sem classificação.

## Amostras e padrões observados

- O arquivo começa com `#EXTM3U` e metadados de sessão; os primeiros registros são rádios do grupo `RÁDIOS FM ✨`.
- O arquivo termina com episódios de `Masamune-kun's Revenge` (`S01E09` a `S02E01`) no grupo `SÉRIES / CRUNCHOROLL ⚔️`.
- Maiores grupos: `SÉRIES / NETFLIX ⚡` (26.963), `SÉRIES / GLOBOPLAY ⭐` (16.932), `SÉRIES / AMAZON PRIME ▶️` (15.065), `SÉRIES / DISCOVERY + ✔️` (7.153), `SÉRIES / DIRECTV ⚡` (3.480).
- Títulos com mojibake foram preservados no texto original, por exemplo `RADIO ForrÃ³`, `RADIO EletrÃ´nica`, `RADIO Sertanejo RomÃ¢ntico` e `RADIO RomÃ¢nticas`; a normalização de busca/deduplicação é separada da apresentação.
- A normalização de identidade preserva pontuação significativa (apóstrofos, `!`), evitando unir séries distintas apenas por pontuação.

## Comparação com o relatório anterior

Os números foram reproduzidos de forma independente e coincidem com o relatório anterior da R2:

| Métrica | Anterior | Verificação atual |
|---|---:|---:|
| Registros | 78.178 | 78.178 |
| Filmes | 6 | 6 |
| Séries | 3.167 | 3.167 |
| Episódios | 78.146 | 78.146 |
| Canais/rádios | 26 | 26 |
| Inválidos | 0 | 0 |
| Duplicados | 0 | 0 |
| Temporadas distintas | 29 | 29 (0–38) |

## Situação de publicação

Não publicado neste repositório porque todas as 78.178 URLs de mídia contêm credenciais embutidas no caminho (estrutura Xtream). O bloqueio atende à regra de não publicar credenciais mesmo em listas antigas. Os metadados agregados desta análise são públicos apenas neste relatório; nenhuma URL ou credencial do arquivo foi reproduzida.
