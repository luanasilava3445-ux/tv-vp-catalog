# tv-vp-catalog

Catálogos, listas e índices independentes do TV-VP.

Repositório separado do aplicativo principal `tv-vp`: contém apenas listas aprovadas, seus índices/manifestos e documentação de integridade. Não contém código do player, rotas, autenticação, painel administrativo, banco de dados ou credenciais.

## Situação atual (importante)

- Repositório **privado** (a visibilidade só pode ser alterada após aprovação explícita).
- **2 listas originais aprovadas e publicadas**, com cópia fiel e SHA-256 conferido:
  - `raw/original/canais/CanaisBR03.m3u8` (76 canais)
  - `raw/original/infantil/Infantilm3u.txt` (22 canais infantis)
- **16 listas candidatas bloqueadas** por conterem credenciais/tokens/URLs sensíveis. Elas **não** estão neste repositório; permanecem preservadas no projeto TV-VP.
- **98 registros de canais** indexados. Índices de filmes, séries, episódios e rádio estão marcados como `unavailable` porque todas as listas locais dessas categorias foram bloqueadas na auditoria de segurança.
- Nenhuma credencial, token, cookie ou URL de fonte bloqueada foi copiada para este repositório.

Consulte `reports/inventory.json`, `reports/validation.json`, `reports/migration-report.md` e `reports/lista_001-analysis.md` para as evidências completas.

## Estrutura

```text
tv-vp-catalog/
├── README.md
├── LICENSE
├── .gitignore
├── raw/
│   ├── original/
│   │   ├── canais/CanaisBR03.m3u8
│   │   ├── infantil/Infantilm3u.txt
│   │   └── README.md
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

As pastas de categorias sem listas aprovadas foram omitidas de propósito para não criar catálogos vazios apresentados como completos.

## Categorias e formatos

| Categoria | Lista aprovada | Registros | Formato |
|---|---|---:|---|
| canais | `CanaisBR03.m3u8` | 76 | M3U8 com URLs HLS diretas |
| infantil | `Infantilm3u.txt` | 22 | M3U em arquivo `.txt` |

Os dados estruturados preservam título original, grupo/categoria, logo (quando existente), arquivo de origem e URL de reprodução aprovada. Não foram inventados anos, temporadas, episódios, gêneros, sinopses ou fontes.

## Como consultar os manifestos

- Versão e caminhos oficiais: `manifests/version.json`
- Lista de arquivos versionados e hashes: `manifests/files.json`
- Resumo estatístico: `manifests/statistics.json`
- Checksums SHA-256: `manifests/checksums.json`
- Índice principal: `indexes/catalog-index.json`
- Índice de canais: `indexes/channels-index.json`

`manifests/checksums.json` cobre todos os arquivos versionados, exceto ele próprio. `manifests/files.json` cobre todos, exceto `files.json` e `checksums.json` (hash de `files.json` está em `checksums.json`).

## Como baixar as listas

Enquanto o repositório estiver **privado**, o acesso exige autenticação no GitHub (clone SSH/HTTPS ou API autenticada). `raw.githubusercontent.com` não é público nessa condição.

- Clone: `git clone git@github.com:luanasilava3445-ux/tv-vp-catalog.git`
- Lista de canais: `raw/original/canais/CanaisBR03.m3u8`
- Lista infantil: `raw/original/infantil/Infantilm3u.txt`

Se o repositório se tornar público no futuro (somente após aprovação explícita), os caminhos diretos serão:

- `https://raw.githubusercontent.com/luanasilava3445-ux/tv-vp-catalog/main/manifests/version.json`
- `https://raw.githubusercontent.com/luanasilava3445-ux/tv-vp-catalog/main/indexes/catalog-index.json`
- `https://raw.githubusercontent.com/luanasilava3445-ux/tv-vp-catalog/main/raw/original/canais/CanaisBR03.m3u8`
- `https://raw.githubusercontent.com/luanasilava3445-ux/tv-vp-catalog/main/raw/original/infantil/Infantilm3u.txt`

## Como verificar versão e integridade

1. Leia `manifests/version.json` e compare `catalogVersion`.
2. Baixe/abra `manifests/checksums.json` e revise `manifests/files.json`.
3. No diretório do repositório, execute:

```bash
python3 scripts/verify_repo.py
```

O verificador confere: existência e tamanho dos arquivos, SHA-256 de todos os arquivos, JSON válido, consistência de contagens, ausência de arquivos vazios, integridade das cópias raw conforme `raw/manifests/raw-files.json`, IDs/URLs duplicados e padrões de URLs sensíveis (tokens/credenciais) nos arquivos publicados.

## Como adicionar novas listas

1. Audite o arquivo original em busca de credenciais, tokens, cookies, parâmetros sensíveis, HTML disfarçado de lista, mojibake, duplicatas e integridade.
2. Não copie arquivo com credenciais para o repositório. Isole-o e registre a ocorrência no inventário/relatório.
3. Copie o arquivo aprovado para `raw/original/<categoria>/` mantendo o nome original e confira o SHA-256 antes/depois.
4. Gere/atualize os JSONs em `catalog/` e `indexes/` sem inventar metadados e sem colocar URLs sensíveis.
5. Atualize `raw/manifests/raw-files.json`, `reports/inventory.json`, `reports/validation.json`, `manifests/statistics.json`, `manifests/files.json`, `manifests/checksums.json` e `manifests/version.json`.
6. Execute `python3 scripts/verify_repo.py` antes de commitar.

## Preparação para futura integração com o Catalog Engine

O repositório está pronto para uma integração futura e controlada com `src/lib/catalog-engine/` do TV-VP, sem integração automática nesta etapa:

1. O cliente deve consultar `manifests/version.json` para descobrir versão e caminhos.
2. Comparar `catalogVersion`/hashes com o cache local.
3. Baixar apenas arquivos alterados usando `manifests/files.json` e `manifests/checksums.json`.
4. Validar SHA-256 e JSON antes de aplicar.
5. Importar os dados preservando snapshot anterior em caso de falha.
6. Manter cache local e carregar episódios sob demanda quando houver fontes aprovadas para isso.
7. Não depender de uma única fonte de catálogo e nunca aceitar credenciais embutidas em URLs publicadas.

Nesta missão não foram alterados o player, rotas de produção, autenticação, painel administrativo, banco de dados nem o Catalog Engine existente. O repositório principal `tv-vp` não foi modificado.

## Limitações e pendências

- 16 listas locais (incluindo `lista_001.txt` e as listas grandes de séries/filmes) estão bloqueadas por credenciais/tokens em URLs; precisam de revisão/rotação de credenciais ou autorização específica antes de qualquer publicação.
- Índices de filmes, séries, episódios e rádio estão indisponíveis até existir fonte aprovada.
- A visibilidade do repositório é privada; não há URLs públicas ativas.
- Consulte `reports/migration-report.md` para o relatório final da migração.
