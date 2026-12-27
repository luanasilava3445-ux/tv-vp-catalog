#!/usr/bin/env python3
"""Verificador de integridade do repositório tv-vp-catalog.

Uso:
    python3 scripts/verify_repo.py
    python3 scripts/verify_repo.py --source-root /caminho/do/tv-vp

Confere manifestos, checksums, catálogos, índices, cópias raw e ausência de
padrões de credenciais/tokens nas URLs publicadas. Usa apenas a biblioteca
padrão do Python 3.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

REPO_ROOT = Path(__file__).resolve().parent.parent

CREDENTIAL_HOSTS = {
    "acaidopt.org",
    "dns.explouddev.com",
    "dbonline.tech-cdn.top",
    "offthesun.net",
}
SENSITIVE_PARAM_RE = re.compile(
    r"^(?:token|access_token|auth|authorization|pass|password|passwd|pwd|senha|"
    r"secret|signature|sig|lsig|expire|ei|ip|cookie|session|sjwt|api_key|apikey|key)$",
    re.I,
)
URL_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9+.-]*://[^\s\"'<>]+")
APPROVED_RAW_DATA = {
    "raw/original/canais/CanaisBR03.m3u8",
    "raw/original/infantil/Infantilm3u.txt",
}
REQUIRED_PATHS = [
    "README.md",
    "LICENSE",
    ".gitignore",
    "raw/original/README.md",
    "raw/manifests/raw-files.json",
    "catalog/README.md",
    "catalog/channels/channels.json",
    "indexes/catalog-index.json",
    "indexes/channels-index.json",
    "indexes/movies-index.json",
    "indexes/series-index.json",
    "manifests/version.json",
    "manifests/files.json",
    "manifests/checksums.json",
    "manifests/statistics.json",
    "reports/inventory.json",
    "reports/validation.json",
    "reports/migration-report.md",
    "reports/lista_001-analysis.md",
    "schemas/catalog.schema.json",
    "schemas/manifest.schema.json",
    "scripts/verify_repo.py",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def tracked_files(root: Path) -> list[str]:
    out: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if rel.startswith(".git/") or rel == ".git":
            continue
        if rel.startswith("__pycache__/") or "/__pycache__/" in rel:
            continue
        if rel.startswith(".pytest_cache/") or "/.pytest_cache/" in rel:
            continue
        out.append(rel)
    return out


def sensitive_url_issues(text: str) -> list[str]:
    issues: list[str] = []
    for match in URL_RE.finditer(text):
        raw = match.group(0).rstrip("),;")
        try:
            parsed = urlsplit(raw)
        except ValueError:
            issues.append("URL malformada")
            continue
        host = (parsed.hostname or "").lower()
        if parsed.username or parsed.password:
            issues.append(f"userinfo embutido em URL ({host or 'sem host'})")
        if host in CREDENTIAL_HOSTS:
            issues.append(f"host com credenciais conhecido ({host})")
        if host == "manifest.googlevideo.com":
            issues.append("URL googlevideo assinada")
        query_keys = [k for k, _ in parse_qsl(parsed.query, keep_blank_values=True)]
        if host == "hqf6tcxuhk.singularcdn.net.br" and "sjwt" in query_keys:
            issues.append("token JWT sjwt")
        if host == "www.dailymotion.com" and set(query_keys) & {"sec", "dmTs", "dmV1st"}:
            issues.append("token de sessão Dailymotion")
        for key in query_keys:
            if SENSITIVE_PARAM_RE.match(key):
                issues.append(f"parâmetro sensível '{key}' em query string")
        if "sjwt=" in raw.lower():
            issues.append("parâmetro sjwt em URL")
    return issues


class Checks:
    def __init__(self) -> None:
        self.items: list[dict] = []

    def add(self, name: str, passed: bool, detail: str) -> None:
        self.items.append({"name": name, "passed": bool(passed), "detail": detail})

    def ok(self) -> bool:
        return all(item["passed"] for item in self.items)


def run_checks(root: Path, source_root: Path | None) -> Checks:
    checks = Checks()
    tracked = tracked_files(root)
    tracked_set = set(tracked)

    # Arquivos obrigatórios e proibições
    missing = [rel for rel in REQUIRED_PATHS if rel not in tracked_set]
    checks.add("arquivos_obrigatorios", not missing, "todos presentes" if not missing else f"ausentes: {missing}")
    forbidden_names = [
        rel for rel in tracked
        if rel == ".env" or rel.startswith(".env.") and rel != ".env.example"
        or rel.endswith((".pem", ".key", ".p12", ".pfx"))
        or rel.startswith(("node_modules/", ".git/"))
        or "/.git/" in rel
    ]
    checks.add("sem_arquivos_de_segredos_ou_dependencias", not forbidden_names,
               "nenhum arquivo proibido" if not forbidden_names else f"encontrados: {forbidden_names}")
    empty_files = [rel for rel in tracked if (root / rel).stat().st_size == 0]
    checks.add("sem_arquivos_vazios", not empty_files,
               "nenhum arquivo vazio" if not empty_files else f"vazios: {empty_files}")

    # JSON válidos
    bad_json = []
    for rel in tracked:
        if rel.endswith(".json"):
            try:
                load_json(root / rel)
            except Exception as exc:  # noqa: BLE001
                bad_json.append(f"{rel}: {exc}")
    checks.add("json_valido", not bad_json,
               "todos os JSONs fazem parse" if not bad_json else "; ".join(bad_json))

    # Cobertura e hashes dos manifestos
    try:
        files_manifest = load_json(root / "manifests/files.json")
        checksums_manifest = load_json(root / "manifests/checksums.json")
        files_map = {e["path"]: e for e in files_manifest["files"]}
        checks_map = {e["path"]: e for e in checksums_manifest["files"]}
        expected_files = tracked_set - {"manifests/files.json", "manifests/checksums.json"}
        expected_checks = tracked_set - {"manifests/checksums.json"}
        files_match = set(files_map) == expected_files
        checks_match = set(checks_map) == expected_checks
        checks.add("files_json_cobertura", files_match,
                   "cobertura exata" if files_match else
                   f"faltando={sorted(expected_files - set(files_map))} extra={sorted(set(files_map) - expected_files)}")
        checks.add("checksums_json_cobertura", checks_match,
                   "cobertura exata" if checks_match else
                   f"faltando={sorted(expected_checks - set(checks_map))} extra={sorted(set(checks_map) - expected_checks)}")
        mismatches: list[str] = []
        for rel, entry in files_map.items():
            path = root / rel
            if not path.is_file():
                mismatches.append(f"{rel}: ausente")
                continue
            if entry.get("bytes") != path.stat().st_size:
                mismatches.append(f"{rel}: tamanho divergente")
            if entry.get("sha256") != sha256_file(path):
                mismatches.append(f"{rel}: sha256 divergente")
        for rel, entry in checks_map.items():
            path = root / rel
            if not path.is_file():
                mismatches.append(f"{rel}: ausente (checksums)")
                continue
            if entry.get("sha256") != sha256_file(path):
                mismatches.append(f"{rel}: sha256 divergente (checksums)")
            if "bytes" in entry and entry.get("bytes") != path.stat().st_size:
                mismatches.append(f"{rel}: tamanho divergente (checksums)")
        checks.add("hashes_dos_manifestos", not mismatches,
                   "todos os arquivos versionados conferem" if not mismatches else "; ".join(mismatches[:10]))
    except Exception as exc:  # noqa: BLE001
        checks.add("manifestos_legiveis", False, f"erro ao ler manifestos: {exc}")

    # Raw: manifesto, disco e origem opcional
    try:
        raw_manifest = load_json(root / "raw/manifests/raw-files.json")
        raw_entries = {e["stored_path"]: e for e in raw_manifest["files"]}
        raw_on_disk = {
            rel for rel in tracked
            if rel.startswith("raw/original/") and not rel.endswith("README.md")
        }
        sets_ok = set(raw_entries) == raw_on_disk == APPROVED_RAW_DATA
        checks.add("raw_lista_de_arquivos", sets_ok,
                   "somente as 2 listas aprovadas" if sets_ok else
                   f"manifesto={sorted(raw_entries)} disco={sorted(raw_on_disk)}")
        raw_errors: list[str] = []
        for rel, entry in raw_entries.items():
            path = root / rel
            if not path.is_file():
                raw_errors.append(f"{rel}: ausente")
                continue
            actual = sha256_file(path)
            if entry.get("sha256_after_copy_stored") != actual:
                raw_errors.append(f"{rel}: hash divergente do manifesto raw")
            if entry.get("bytes") != path.stat().st_size:
                raw_errors.append(f"{rel}: tamanho divergente do manifesto raw")
            if source_root is not None:
                original = source_root / entry["original_path"]
                if not original.is_file():
                    raw_errors.append(f"{rel}: original não encontrado em {entry['original_path']}")
                elif sha256_file(original) != actual:
                    raw_errors.append(f"{rel}: cópia difere do original do projeto")
        checks.add("raw_integridade_e_fidelidade", not raw_errors,
                   "cópias fiéis com SHA-256 conferido" if not raw_errors else "; ".join(raw_errors))
    except Exception as exc:  # noqa: BLE001
        raw_entries = {}
        checks.add("raw_manifesto_legivel", False, f"erro ao ler raw/manifests/raw-files.json: {exc}")

    # Catálogo e índices
    try:
        channels = load_json(root / "catalog/channels/channels.json")
        channels_index = load_json(root / "indexes/channels-index.json")
        catalog_index = load_json(root / "indexes/catalog-index.json")
        movies_index = load_json(root / "indexes/movies-index.json")
        series_index = load_json(root / "indexes/series-index.json")

        items = channels.get("items", [])
        ids = [item.get("id") for item in items]
        urls = [item.get("playback", {}).get("url") for item in items]
        catalog_issues: list[str] = []
        if channels.get("status") != "available":
            catalog_issues.append("status do catálogo de canais não é available")
        if channels.get("count") != len(items) or len(items) == 0:
            catalog_issues.append("count/items inválido no catálogo de canais")
        if len(set(ids)) != len(ids):
            catalog_issues.append("IDs duplicados")
        if len(set(urls)) != len(urls):
            catalog_issues.append("URLs duplicadas")
        for item in items:
            if item.get("type") != "channel" or not str(item.get("title", "")).strip():
                catalog_issues.append("registro sem título ou tipo channel")
                break
            playback = item.get("playback") or {}
            if not str(playback.get("url", "")).startswith(("http://", "https://")):
                catalog_issues.append("URL de reprodução não HTTP(S)")
                break
            if not playback.get("format"):
                catalog_issues.append("formato de reprodução ausente")
                break
        if channels_index.get("status") != "available" or channels_index.get("count") != len(items):
            catalog_issues.append("índice de canais inconsistente")
        if channels_index.get("items") != items:
            catalog_issues.append("itens do índice de canais diferem do catálogo")
        if channels_index.get("catalogPath") != "catalog/channels/channels.json":
            catalog_issues.append("catalogPath do índice de canais incorreto")
        if catalog_index.get("counts", {}).get("channels") != len(items):
            catalog_issues.append("contagem de canais no catalog-index divergente")
        if catalog_index.get("status") != "partial":
            catalog_issues.append("status do catalog-index deveria ser partial")
        if "channels" not in catalog_index.get("availableCategories", []):
            catalog_issues.append("channels ausente em availableCategories")
        for cat in ("movies", "series", "episodes", "radio"):
            if cat not in catalog_index.get("unavailableCategories", []):
                catalog_issues.append(f"{cat} deveria estar em unavailableCategories")
        idx_info = catalog_index.get("indexes", {})
        if idx_info.get("channels", {}).get("count") != len(items):
            catalog_issues.append("indexes.channels.count divergente")
        for cat, payload, rel in (("movies", movies_index, "indexes/movies-index.json"),
                                  ("series", series_index, "indexes/series-index.json")):
            if payload.get("status") != "unavailable" or payload.get("count") != 0 or payload.get("items") != []:
                catalog_issues.append(f"{rel} deve estar explicitamente unavailable/vazio")
            if not str(payload.get("reason", "")).strip():
                catalog_issues.append(f"{rel} sem justificativa")
            info = idx_info.get(cat, {})
            if info.get("path") != rel or info.get("status") != "unavailable" or info.get("count") != 0:
                catalog_issues.append(f"indexes.{cat} inconsistente no catalog-index")
        if channels.get("sources") and raw_entries:
            for source in channels["sources"]:
                raw_entry = raw_entries.get(source.get("stored_path"))
                if raw_entry is None:
                    catalog_issues.append("fonte do catálogo ausente no manifesto raw")
                elif raw_entry.get("sha256_after_copy_stored") != source.get("sha256"):
                    catalog_issues.append(f"hash da fonte {source.get('source_file')} difere do raw")
        checks.add("catalogo_e_indices", not catalog_issues,
                   f"{len(items)} canais consistentes e categorias indisponíveis explícitas"
                   if not catalog_issues else "; ".join(catalog_issues))
        catalog_count = len(items)
    except Exception as exc:  # noqa: BLE001
        catalog_count = -1
        checks.add("catalogo_legivel", False, f"erro ao validar catálogo/índices: {exc}")

    # Inventário e coerência com o que foi publicado
    try:
        inv = load_json(root / "reports/inventory.json")
        inv_files = inv.get("files", [])
        summary = inv.get("summary", {})
        approved = [e for e in inv_files if e.get("migration_status") == "approved"]
        blocked = [e for e in inv_files if e.get("migration_status") == "blocked_sensitive"]
        excluded = [e for e in inv_files if e.get("migration_status") not in ("approved", "blocked_sensitive")]
        issues: list[str] = []
        if summary.get("catalog_candidates_approved") != len(approved):
            issues.append("contagem de aprovados divergente")
        if summary.get("catalog_candidates_blocked_sensitive") != len(blocked):
            issues.append("contagem de bloqueados divergente")
        if summary.get("catalog_candidates_found") != len(approved) + len(blocked):
            issues.append("total de candidatos divergente")
        if summary.get("other_artifacts_inventoried") != len(excluded):
            issues.append("contagem de artefatos excluídos divergente")
        if len(approved) != len(raw_entries):
            issues.append("aprovados no inventário diferem das cópias raw")
        if not blocked:
            issues.append("nenhum bloqueado registrado")
        for entry in blocked:
            if not entry.get("sensitive") or any(int(v or 0) <= 0 for v in [sum(entry.get("sensitive_indicators", {}).values())]):
                issues.append(f"bloqueado sem indicador sensível: {entry.get('original_path')}")
            if not str(entry.get("publication_reason", "")).startswith("Bloqueado"):
                issues.append(f"bloqueado sem motivo: {entry.get('original_path')}")
            for banned in (entry.get("name"), entry.get("original_path")):
                if banned and (root / str(banned)).exists():
                    issues.append(f"arquivo bloqueado presente no repositório: {banned}")
        for entry in approved:
            stored = next((r for r in raw_entries.values() if r.get("original_path") == entry.get("original_path")), None)
            if stored is None:
                issues.append(f"aprovado sem cópia raw: {entry.get('original_path')}")
            elif stored.get("sha256_after_copy_stored") != entry.get("sha256"):
                issues.append(f"hash divergente entre inventário e raw: {entry.get('original_path')}")
        inventory_text = (root / "reports/inventory.json").read_text(encoding="utf-8")
        if "://" in inventory_text:
            issues.append("inventário contém URL (deveria apenas registrar caminhos/hashes/contagens)")
        if catalog_count >= 0:
            cat_idx = load_json(root / "indexes/catalog-index.json")
            raw_sources = cat_idx.get("rawSources", {})
            if raw_sources.get("approved") != len(approved) or raw_sources.get("blockedSensitive") != len(blocked):
                issues.append("rawSources do catalog-index diverge do inventário")
        checks.add("inventario_e_bloqueios", not issues,
                   f"{len(approved)} aprovados e {len(blocked)} bloqueados coerentes, sem URLs no inventário"
                   if not issues else "; ".join(issues))
    except Exception as exc:  # noqa: BLE001
        checks.add("inventario_legivel", False, f"erro ao validar inventário: {exc}")

    # Varredura de URLs sensíveis nos dados publicados
    scan_paths = sorted(APPROVED_RAW_DATA | {
        rel for rel in tracked
        if rel.startswith("catalog/") and rel.endswith(".json")
        or rel.startswith("indexes/") and rel.endswith(".json")
    })
    scan_issues: list[str] = []
    for rel in scan_paths:
        path = root / rel
        if not path.is_file():
            scan_issues.append(f"{rel}: ausente")
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        found = sensitive_url_issues(text)
        if found:
            scan_issues.append(f"{rel}: {found[0]}")
    checks.add("urls_publicadas_sem_credenciais_ou_tokens", not scan_issues,
               "nenhum padrão sensível nas URLs publicadas" if not scan_issues else "; ".join(scan_issues))

    # Relatório de validação e esquemas
    try:
        validation = load_json(root / "reports/validation.json")
        v_ok = (
            validation.get("allPassed") is True
            and validation.get("summary", {}).get("failed") == 0
            and isinstance(validation.get("checks"), list)
            and len(validation.get("checks", [])) > 0
        )
        checks.add("relatorio_de_validacao_local", v_ok,
                   "reports/validation.json aprovado sem falhas" if v_ok else "validation.json inválido ou com falhas")
    except Exception as exc:  # noqa: BLE001
        checks.add("relatorio_de_validacao_legivel", False, f"erro ao ler validation.json: {exc}")

    try:
        cat_schema = load_json(root / "schemas/catalog.schema.json")
        man_schema = load_json(root / "schemas/manifest.schema.json")
        schemas_ok = bool(cat_schema.get("$defs", {}).get("record")) and "repository" in man_schema.get("properties", {})
        checks.add("esquemas_json", schemas_ok,
                   "catalog.schema.json e manifest.schema.json presentes" if schemas_ok else "esquema incompleto")
    except Exception as exc:  # noqa: BLE001
        checks.add("esquemas_legiveis", False, f"erro ao ler esquemas: {exc}")

    return checks


def main() -> int:
    parser = argparse.ArgumentParser(description="Verifica integridade do tv-vp-catalog")
    parser.add_argument("--repo-root", default=str(REPO_ROOT), help="Diretório do repositório de catálogo")
    parser.add_argument("--source-root", default=None, help="Diretório do tv-vp para conferir fidelidade das cópias raw")
    args = parser.parse_args()

    root = Path(args.repo_root).resolve()
    source_root = Path(args.source_root).resolve() if args.source_root else None
    checks = run_checks(root, source_root)
    for item in checks.items:
        status = "OK" if item["passed"] else "FAIL"
        print(f"[{status}] {item['name']}: {item['detail']}")
    passed = sum(1 for c in checks.items if c["passed"])
    failed = len(checks.items) - passed
    print(f"RESULTADO: {passed}/{len(checks.items)} verificações OK, {failed} falha(s)")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
