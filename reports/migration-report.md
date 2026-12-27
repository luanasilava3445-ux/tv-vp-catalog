# Relatório de migração — `tv-vp-catalog`

- **Gerado em:** 2026-12-27T02:13:21Z
- **Catalog version:** `1.0.0`
- **Repositório:** [https://github.com/luanasilava3445-ux/tv-vp-catalog](https://github.com/luanasilava3445-ux/tv-vp-catalog) — **privado**, branch `main`
- **Descrição:** Catálogos, listas e índices independentes do TV-VP
- **Origem:** projeto `tv-vp` (branch `main`, HEAD `0a69056` no momento da auditoria), que **não foi alterado, commitado nem publicado** nesta missão.

## A) Escopo, regras e método

Esta missão criou um repositório independente para listas/catálogos do TV-VP, sem código do aplicativo principal, sem deploy e sem integração automática. Foram seguidos os critérios:

- Não copiar `.git`, `node_modules`, builds, caches, `.env`, chaves, logs de credenciais ou qualquer segredo.
- Copiar para `raw/original/` somente listas aprovadas, com nome original, cópia byte a byte e SHA-256 conferido antes/depois.
- **Bloquear** qualquer lista cuja URL contenha credenciais (usuário/senha Xtream no path), tokens/JWT (`sjwt`), parâmetros sensíveis (`token`, `auth`, etc.) ou URLs assinadas (`googlevideo` com `sig`/`lsig`/`expire`/`ip`).
- Não publicar valores de URLs/credenciais dos bloqueados em nenhum relatório; registrar apenas caminho original, tamanho, hash, contagens e descrição de risco.
- Preservar `#EXTM3U`, `#EXTINF`, títulos, grupos e URLs originais das listas aprovadas (inclusive mojibake, sem “corrigir” o texto original).
- Não inventar títulos, anos, temporadas, episódios ou catálogos vazios apresentados como completos.
- Não baixar mídia nem usar Git LFS.

Método: inventário de arquivos candidatos em `public/tv/`, raiz e `scripts/offline/`; leitura local (com URLs de arquivos bloqueados analisadas apenas em memória para contagem por host/tipo de parâmetro, sem persistir valores); conferência de integridade; geração de catálogo/índices/manifestos; validação local; criação do repositório privado; push e verificação remota.

## B) Inventário do projeto TV-VP e triagem

- **18 candidatos a catálogo/lista** encontrados.
- **2 aprovados** e copiados para `raw/original/` (76 + 22 = **98 registros de canais**).
- **16 bloqueados** por credenciais/tokens/URLs sensíveis — **nenhum foi copiado**.
- **6 artefatos relacionados excluídos** por não serem listas de catálogo (índice binário do app, JSON vazio, estado/cache e relatórios operacionais; um deles, `report.json`, contém URLs com credenciais e também foi bloqueado).
- Também ficaram fora do repositório: `.env` e demais segredos (não lidos), `src/`, recursos do player, scripts do app, `results/`, `node_modules/`, `.git/`, builds e caches.

Resumo por categoria dos candidatos: {"adultos": 1, "canais": 5, "infantil": 1, "miscellaneous": 1, "series": 10}. Por extensão: {"(sem extensão)": 2, ".m3u": 1, ".m3u8": 1, ".txt": 14}.

### Artefatos excluídos (não são listas)

| Caminho original | Bytes | Status | Motivo |
|---|---:|---|---|
| `public/tv/catalog-extra.json` | 2 | excluded_empty | Excluído: arquivo JSON vazio ({}), sem catálogo ou metadados. |
| `public/tv/catalog.idx` | 3.666.060 | excluded_app_index | Excluído: índice binário interno do aplicativo TV-VP, sem registros textuais/URLs; não é lista independente. |
| `public/tv/stream-report.json` | 1.404 | excluded_operational_report | Excluído: relatório operacional de verificação; não é lista de catálogo. |
| `report.json` | 1.019 | excluded_sensitive_operational_report | Excluído e bloqueado: relatório operacional contém URLs com credenciais embutidas (5 ocorrência(s)); não publicado. |
| `scripts/offline/report.json` | 1.404 | excluded_operational_report | Excluído: relatório operacional de verificação; não é lista de catálogo. |
| `scripts/offline/state.json` | 10.159.217 | excluded_cache | Excluído: estado/cache operacional do verificador; não é lista de catálogo. |

## C) Arquivos aprovados e publicados

| Caminho publicado | Caminho original | Bytes | Registros | SHA-256 |
|---|---|---:|---:|---|
| `raw/original/canais/CanaisBR03.m3u8` | `public/tv/CanaisBR03.m3u8` | 7842 | 76 | `7e046004b8e3d42d13eda5a897cfaa772bef58ca1483f83ee060ff806d06fa1f` |
| `raw/original/infantil/Infantilm3u.txt` | `public/tv/Infantilm3u.txt` | 8643 | 22 | `3cbc89c50b4ca609af4480a441c051939f95143201d02da668a0ffd84d0c426a` |

- `CanaisBR03.m3u8`: M3U8 de canais com URLs HLS diretas (`/play/<código>/index.m3u8`), sem query string, sem credenciais ou tokens. **76 canais**, todos distintos.
- `Infantilm3u.txt`: M3U em `.txt` com **22 canais infantis** no grupo `🎈Infantil`. Auditoria específica dos parâmetros de query: apenas parâmetros públicos de cliente Pluto/ottera (`deviceId`, `advertisingId`, `deviceLat`, `deviceLon`, `deviceDNT`, `deviceMake`, `deviceModel`, `deviceType`, `deviceVersion`, `appVersion`, `i`) com valores constantes/genéricos (latitude/longitude `0`, identificadores constantes, sem token de autenticação, cookie ou senha). Não há credencial de assinatura/stream. Aprovado e preservado integralmente.
- Os demais hosts usados nas listas aprovadas são `stmv1.srvif.com`, `video03.logicahost.com.br`, `alanza.iptv2022.com` e `stream.ads.ottera.tv`, além de logos públicos em `raw.githubusercontent.com/mariosanthos/arquivos`.

Dados estruturados gerados sem inventar metadados:

- `catalog/channels/channels.json`: **98 canais** (`collection`: `canais` 76, `infantil` 22), com título, grupo/categoria, logo (quando existente no `#EXTINF`), arquivo de origem e URL de reprodução original.
- `indexes/channels-index.json`: índice dos 98 canais.
- `indexes/catalog-index.json`: status `partial`; `channels` disponível; `movies`, `series`, `episodes` e `radio` indisponíveis.
- `indexes/movies-index.json` e `indexes/series-index.json`: explicitamente `status: "unavailable"`, `count: 0`, `items: []`, com motivo apontando o inventário — não são catálogos completos nem dados inventados.

## D) Arquivos bloqueados e pendências

Os 16 arquivos abaixo **não foram copiados** para o repositório. Eles permanecem intactos no projeto TV-VP. Os valores das URLs/credenciais não são reproduzidos aqui nem em qualquer arquivo publicado; as colunas mostram apenas caminho, tamanho, estimativa de registros, tipo de risco e hash SHA-256.

| Caminho original | Bytes | Registros (est.) | Risco detectado | SHA-256 |
|---|---:|---:|---|---|
| `adultos.m3u` | 2.440.717 | 1.797 | credenciais Xtream embutidas no path (1796 URLs) | `411e79463b43680acf33d0e83310560a70772916c08c8b2a897ebd8b4abebbea` |
| `catalogo.txt` | 156.310 | 393 | credenciais Xtream embutidas no path (321 URLs); 60 parâmetro(s) sensível(is) em query | `74c5bdbb05b5d9275b711fdc114f4792e05f9f570c205cf199af9850076178ff` |
| `lista_007.txt` | 26.214.361 | 95.632 | credenciais Xtream embutidas no path (95631 URLs) | `98203499df94436d7b94f1ecaae398e138d149674e2370a69fc98064f4a272e4` |
| `public/tv/lista.txt` | 23.102 | 68 | credenciais Xtream embutidas no path (5 URLs) | `c8cc8e8c13821e262ca0ce3bf0494670f26c66f20ab46b05deb2a982dd0fadf9` |
| `public/tv/lista2m3u` | 23.288 | 106 | 1 parâmetro(s) sensível(is) em query; 1 URL com JWT sjwt; 1 URL com token de sessão | `f76cbf5b50f748923a2b2a1ccf4cb98d7a80f01a41ecfca09fee1943fd6a8754` |
| `public/tv/lista_001.txt` | 19.845.399 | 78.178 | credenciais Xtream embutidas no path (78178 URLs) | `411e1be7570fb0d944f5bb2888d3b10f139afadeb19cf643b17bc7a4618107c4` |
| `public/tv/lista_002.txt` | 26.214.311 | 90.437 | credenciais Xtream embutidas no path (90437 URLs) | `2a74f601828585032242579b6a086b97cf3a5c9072b039b223de92d23b3d74f5` |
| `public/tv/lista_003.txt` | 26.214.283 | 88.126 | credenciais Xtream embutidas no path (88126 URLs) | `1ce9fe631a0130871769143ceec4a8fa5f46ec315565b6fe004fe6927739c64f` |
| `public/tv/lista_004.txt` | 15.075.720 | 50.203 | credenciais Xtream embutidas no path (50203 URLs) | `26a37bf81edae940d797431cdf196cd0fae07e7e1510eac921e6b082991c6422` |
| `public/tv/lista_005.txt` | 26.214.294 | 82.816 | credenciais Xtream embutidas no path (82816 URLs); 2 parâmetro(s) sensível(is) em query | `4f2e9835f3f47c75393073c2fc7826538f80c826f56f50682fe35906d8977998` |
| `public/tv/lista_006.txt` | 26.308.460 | 94.181 | credenciais Xtream embutidas no path (94181 URLs) | `26a015511aa34223f024033bec2e8c8697e184697aebef9d28f3808bfba010bf` |
| `public/tv/lista_008.txt` | 26.214.341 | 93.197 | credenciais Xtream embutidas no path (93197 URLs) | `8f186bb1dfce6728cd3e518ed34da24e6ae0f5fc8988ddc42316acbce5b4f6cc` |
| `public/tv/lista_009.txt` | 9.867.003 | 33.344 | credenciais Xtream embutidas no path (33345 URLs) | `6c6366cfa6826f7c2777557730c154705b3071bbcd9364283f3a5c3ad969c83a` |
| `public/tv/listam3u.txt` | 101.360 | 413 | 1 parâmetro(s) sensível(is) em query; 1 URL com JWT sjwt; 1 URL com token de sessão | `33f1959598c58c245d79a6bb0c758e93fa9dd9b55d623391579e6d1bcbe1f654` |
| `public/tv/sobdemanda` | 77.258 | 286 | 5 URLs googlevideo assinadas | `3ba2a2f6b299d185e3bd7050c8a61db3bc273eef27d17e7b7ee4701652167550` |
| `scripts/offline/offline.txt` | 8.424.920 | 24.278 | credenciais Xtream embutidas no path (24053 URLs) | `0f633ba85f43dfcc723adc9c49fb65786f677aa98f3ca817caa85de2472c05c2` |

Observações e pendências:

1. **Credenciais/Tokens:** os arquivos bloqueados contêm credenciais Xtream embutidas no caminho das URLs, tokens de sessão/JWT (`sjwt`), parâmetros `token`/`auth` e URLs assinadas `googlevideo`. Antes de qualquer publicação futura, essas listas precisam ser sanitizadas/rotacionadas e reauditadas. Não publicar credenciais mesmo em listas antigas.
2. **`lista_001.txt` (Fase 6):** 78.178 entradas classificadas como 78.146 episódios, 6 filmes, 26 canais/rádios, 3.167 séries, temporadas 0–38, 0 inválidas, 0 duplicadas; todas as 78.178 URLs de mídia possuem credenciais no path → **bloqueado**. Análise detalhada em `reports/lista_001-analysis.md`.
3. **Categorias indisponíveis:** filmes, séries, episódios e rádio ficam `unavailable` até existir fonte aprovada. `catalog-extra.json` está vazio e não gerou catálogo; `catalog.idx` é índice binário de hashes do app e não foi publicado como catálogo.
4. **`report.json` (raiz):** relatório de verificação de `lista_001.txt` com 5 URLs contendo credenciais → excluído e bloqueado.
5. **Visibilidade:** o repositório é privado. Torná-lo público exige aprovação explícita.

## E) Estrutura, manifestos e integridade

```text
tv-vp-catalog/
├── README.md
├── LICENSE
├── .gitignore
├── raw/
│   ├── original/
│   │   ├── README.md
│   │   ├── canais/CanaisBR03.m3u8
│   │   └── infantil/Infantilm3u.txt
│   └── manifests/raw-files.json
├── catalog/
│   ├── README.md
│   └── channels/channels.json
├── indexes/
│   ├── catalog-index.json
│   ├── channels-index.json
│   ├── movies-index.json
│   └── series-index.json
├── manifests/
│   ├── version.json
│   ├── files.json
│   ├── statistics.json
│   └── checksums.json
├── reports/
│   ├── inventory.json
│   ├── validation.json
│   ├── migration-report.md
│   └── lista_001-analysis.md
├── schemas/
│   ├── catalog.schema.json
│   └── manifest.schema.json
└── scripts/verify_repo.py
```

- `manifests/checksums.json` cobre todos os arquivos versionados, exceto ele próprio.
- `manifests/files.json` cobre todos os arquivos versionados, exceto `manifests/files.json` e `manifests/checksums.json`.
- `raw/manifests/raw-files.json` registra origem, bytes, linhas, registros e SHA-256 antes/depois da cópia das 2 listas aprovadas.
- `reports/validation.json`: **12/12 verificações aprovadas** antes do commit (JSONs, hashes, IDs/URLs únicos, coerência catálogo/índices/inventário, fidelidade raw, ausência de URLs sensíveis publicadas, arquivos proibidos/vazios e limites do GitHub). Nenhum arquivo publicado chega perto de 100 MB e o total é muito inferior a 500 MB; Git LFS não é necessário.
- `scripts/verify_repo.py` reexecuta as verificações localmente (inclusive comparação opcional com o projeto original via `--source-root`).

## F) Publicação, verificação remota e distribuição

- Repositório privado: `https://github.com/luanasilava3445-ux/tv-vp-catalog` — branch `main`, commit inicial com os arquivos acima.
- Antes do push foram verificados localmente: arquivos, segredos, tamanhos, URLs sensíveis, duplicidades, integridade raw e limites do GitHub.
- Após o push, a verificação remota confere via API/raw autenticado e clone os mesmos caminhos, hashes e manifestos. O resultado remoto (URLs, commit e confirmações) é registrado no relatório de entrega da sessão.
- **Downloads de dados efetivamente publicados:** `raw/original/canais/CanaisBR03.m3u8` e `raw/original/infantil/Infantilm3u.txt` (além de catálogo, índices, manifestos, relatórios e schemas). Índices de filmes/séries são explicitamente indisponíveis; nenhuma lista bloqueada é distribuída.
- Enquanto o repositório for **privado**, o acesso a arquivos e a URLs `raw.githubusercontent.com` exige autenticação; nenhuma URL pública de distribuição está ativa. Caso o repositório se torne público no futuro (somente com aprovação explícita), os caminhos diretos correspondentes serão `https://raw.githubusercontent.com/luanasilava3445-ux/tv-vp-catalog/main/<caminho>` apenas para os arquivos efetivamente publicados listados acima.
- Próximos passos fora desta missão: revisar/rotacionar credenciais das listas bloqueadas, decidir sobre fontes aprovadas para filmes/séries e, se desejado, planejar integração manual com o Catalog Engine do TV-VP.
