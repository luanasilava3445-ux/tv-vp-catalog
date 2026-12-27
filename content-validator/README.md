# Pacote de conteúdo — TV-VP Content Validator

Este diretório é o conteúdo preparado para o repositório privado
`luanasilava3445-ux/tv-vp-catalog` (branch `main`).

## Conteúdo

- `catalogs/`: catálogos JSON (gzip) com metadados; URLs sensíveis não são incluídas.
- `indexes/`: índice dos catálogos e contagens por tipo.
- `encrypted/`: listas originais completas cifradas com **age** (autenticado; perfil padrão do age instalado).
- `manifests/package-manifest.json`: origem, SHA-256 de origem e de cada cifra,
  verificação de descriptografia e chave pública age (a chave privada nunca é incluída).
- `manifests/checksums.json`: SHA-256 de todos os arquivos deste pacote, exceto ele próprio.
- `reports/`: relatórios seguros sem URLs autenticadas.

## Preservação

- Listas já publicadas sem alteração não são duplicadas nem substituídas.
- A chave privada age permanece somente no dispositivo do proprietário, fora do Git.
- Nenhum conteúdo audiovisual é baixado ou hospedado; nenhuma credencial é
  alterada, apagada ou reescrita em texto puro.
