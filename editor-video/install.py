#!/usr/bin/env python3
"""Instalador do editor-video (skill para Claude Code e Codex).

Copia a skill para ~/.claude/skills/editor-video e/ou ~/.codex/skills/editor-video (as pastas
que existirem), instala as dependências com `uv sync` e confere o ffmpeg.

A biblioteca pessoal de trilhas (~/.editor-video/trilhas, ou a pasta de EDITOR_VIDEO_TRILHAS) fica fora
da skill e o instalador nunca mexe nela: ele só conta as trilhas no resumo e se recusa a instalar numa
pasta que contenha a biblioteca.

Só usa a biblioteca padrão e roda em Python 3.9 ou mais novo, então funciona com o Python do
sistema ou com:  uv run --no-project python install.py

Uso:
  python3 install.py                 instala onde achar Claude Code e/ou Codex
  python3 install.py --dest PASTA    instala só nessa pasta (pode repetir)
  python3 install.py --dev           cria um atalho (link) para esta pasta em vez de copiar
  python3 install.py --dry-run       só mostra o que faria
  python3 install.py --no-sync       não roda o uv sync
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import stat
import subprocess
import sys
from pathlib import Path

SKILL_NAME = "editor-video"
SOURCE = Path(__file__).resolve().parent

# Never copied (at any depth).
EXCLUDE_DIR_NAMES = {".venv", ".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache",
                     "node_modules", ".idea", ".vscode"}
EXCLUDE_FILE_NAMES = {".DS_Store", "Thumbs.db", ".env"}
EXCLUDE_SUFFIXES = (".pyc", ".pyo")
# Never copied when they sit at the top of the project (empacotar.py and dist/ build the package for buyers).
EXCLUDE_ROOT_NAMES = {"tests", "SPEC.md", ".claude", "empacotar.py", "dist"}
# Kept from an existing install when updating.
PRESERVE_NAMES = (".env", ".venv")
ENV_BACKUP = f".{SKILL_NAME}.env.bak"   # next to the install, never inside it
# The personal soundtrack library (helpers/trilhas.py) lives outside every install and is never touched here.
LIBRARY_ENV = "EDITOR_VIDEO_TRILHAS"

MIN_PYTHON = (3, 9)
MIN_MACOS_APPLE = (13, 0)   # chip Apple: mlx no macOS 14+, faster-whisper no 13
MIN_MACOS_INTEL = (14, 0)   # Intel: opencv só publica pacote para macOS 14+

UNSUPPORTED_MARKERS = ("no wheels with a matching platform tag", "has no wheels", "no matching distribution",
                       "doesn't have a source distribution or wheel", "not supported on this platform")
BLOCKED_MARKERS = ("os error 4551", "winerror 4551", "application control policy", "controle de aplicativo")
DENIED_MARKERS = ("os error 5)", "access is denied", "acesso negado", "access to the path")
NETWORK_MARKERS = ("failed to fetch", "dns error", "connection refused", "connection reset", "timed out",
                   "could not connect", "network is unreachable", "tls", "certificate", "name or service not known",
                   "failed to download")


# ------------------------------------------------------------------ output

def setup_console() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")  # type: ignore[attr-defined]
        except (AttributeError, ValueError):
            pass


def say(msg: str = "") -> None:
    print(msg, flush=True)


# ------------------------------------------------------------------ paths

def home_dir() -> Path:
    return Path(os.path.expanduser("~"))


def library_dir() -> Path:
    """Where helpers/trilhas.py keeps the personal soundtrack library (same rule as that helper)."""
    raw = (os.environ.get(LIBRARY_ENV) or "").strip()
    return Path(raw).expanduser().absolute() if raw else home_dir() / ".editor-video" / "trilhas"


def library_track_count(lib: Path) -> int | None:
    """Tracks in the library index, or None when there is no library (read-only)."""
    try:
        data = json.loads((lib / "trilhas.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    tracks = data.get("tracks") if isinstance(data, dict) else None
    return len(tracks) if isinstance(tracks, list) else None


def _inside(child: Path, folder: Path) -> bool:
    try:
        child.resolve().relative_to(folder.resolve())
        return True
    except (ValueError, OSError):
        return False


def detect_targets() -> list[tuple[str, Path]]:
    """(agent label, skill destination) for every agent config folder found."""
    home = home_dir()
    claude_base = Path(os.environ["CLAUDE_CONFIG_DIR"]).expanduser() if os.environ.get("CLAUDE_CONFIG_DIR") else home / ".claude"
    codex_base = Path(os.environ["CODEX_HOME"]).expanduser() if os.environ.get("CODEX_HOME") else home / ".codex"
    found = []
    for label, base in (("Claude Code", claude_base), ("Codex", codex_base)):
        if base.is_dir():
            found.append((label, base / "skills" / SKILL_NAME))
    return found


def is_junction(path: Path) -> bool:
    if os.name != "nt":
        return False
    try:
        attrs = os.lstat(str(path)).st_file_attributes  # type: ignore[attr-defined]
    except (OSError, AttributeError):
        return False
    return bool(attrs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def is_link(path: Path) -> bool:
    return path.is_symlink() or is_junction(path)


def remove_link(path: Path) -> None:
    """Remove a symlink or junction without touching what it points to."""
    if path.is_symlink():
        try:
            path.unlink()
        except (IsADirectoryError, PermissionError):
            os.rmdir(str(path))  # directory symlink on Windows
    else:
        os.rmdir(str(path))      # junction


def same_path(a: Path, b: Path) -> bool:
    try:
        return a.resolve() == b.resolve()
    except OSError:
        return False


def looks_like_skill(path: Path) -> bool:
    skill_md = path / "SKILL.md"
    if not skill_md.is_file():
        return False
    try:
        head = skill_md.read_text(encoding="utf-8", errors="replace")[:600]
    except OSError:
        return False
    return f"name: {SKILL_NAME}" in head


def dest_problem(src: Path, dest: Path) -> str | None:
    """Why dest must not be touched, or None. Protects folders that are not ours."""
    lib = library_dir()
    if _inside(lib, dest):
        return (f"a biblioteca de trilhas ({lib}) fica dentro dessa pasta e a instalação apagaria as músicas. "
                f"Escolha outra pasta ou mude {LIBRARY_ENV} para uma pasta fora da skill")
    if _inside(dest, lib):
        return f"essa pasta fica dentro da biblioteca de trilhas ({lib}). Escolha outra pasta"
    if is_link(dest):
        return None
    if dest.exists():
        if same_path(src, dest):
            return None
        if not dest.is_dir():
            return "já existe um arquivo com esse nome"
        if any(dest.iterdir()) and not looks_like_skill(dest):
            return ("essa pasta já tem outros arquivos e não é uma instalação do editor-video. "
                    "Use uma pasta vazia ou .../skills/editor-video")
    try:
        dest.absolute().relative_to(src)
        return "essa pasta fica dentro do próprio projeto. Escolha uma pasta fora dele"
    except ValueError:
        pass
    if dest.exists():
        try:
            src.relative_to(dest.resolve())
            return "o projeto fica dentro dessa pasta. Escolha outra pasta"
        except ValueError:
            pass
    return None


def _force_remove(func, path, _exc) -> None:
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except OSError:
        pass


def rmtree(path: Path) -> None:
    if sys.version_info >= (3, 12):
        shutil.rmtree(str(path), onexc=_force_remove)  # type: ignore[call-arg]
    else:
        shutil.rmtree(str(path), onerror=_force_remove)


def ignore_for(root: Path):
    root = root.resolve()

    def ignore(directory: str, names: list[str]) -> set[str]:
        skip = set()
        at_root = Path(directory).resolve() == root
        for name in names:
            if name in EXCLUDE_DIR_NAMES or name in EXCLUDE_FILE_NAMES or name.endswith(EXCLUDE_SUFFIXES):
                skip.add(name)
            elif at_root and name in EXCLUDE_ROOT_NAMES:
                skip.add(name)
            elif name.startswith(f".{SKILL_NAME}.") and name.endswith((".installing", ".old")):
                skip.add(name)
        return skip

    return ignore


def count_files(root: Path) -> int:
    ignore = ignore_for(root)
    total = 0
    for directory, dirs, files in os.walk(str(root)):
        skipped = ignore(directory, dirs + files)
        dirs[:] = [d for d in dirs if d not in skipped]
        total += sum(1 for f in files if f not in skipped)
    return total


INTERNAL_SFX_DIR = "internos/"


def internal_sounds(src: Path) -> list[str]:
    """Sound effects of src that are for internal use: assets/sfx/sfx.json entries under internos/.

    Those recordings are for the SHK's own use and must not reach buyers (THIRD_PARTY_NOTICES.md, section 4);
    the package made by empacotar.py has none. Everything else in assets/sfx/ is CC0 or made by this
    project's own code, so it ships."""
    try:
        data = json.loads((src / "assets" / "sfx" / "sfx.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(data, dict):
        return []
    return [name for name, entry in data.items()
            if isinstance(entry, dict) and isinstance(entry.get("file"), str)
            and entry["file"].replace("\\", "/").startswith(INTERNAL_SFX_DIR)]


# ------------------------------------------------------------------ platform

def _mac_version(text: str) -> tuple[int, int]:
    parts = [int(p) for p in (text or "0").split(".")[:2] if p.isdigit()]
    return (parts + [0, 0])[0], (parts + [0, 0])[1]


def rosetta_on_apple_silicon() -> bool:
    try:
        out = subprocess.run(["sysctl", "-n", "sysctl.proc_translated"], capture_output=True, text=True, timeout=5).stdout
        return out.strip() == "1"
    except (OSError, subprocess.SubprocessError):
        return False


def platform_problem(system: str, machine: str, mac_version: str = "", env: dict | None = None,
                     translated: bool = False) -> str | None:
    """PT-BR reason this computer cannot run the skill's libraries, or None.

    The locked libraries ship ready-made files for: Mac with Apple chip on macOS 13 or newer (mlx on
    14+, faster-whisper on 13), Intel Mac on macOS 14 or newer (faster-whisper, opencv) and Windows
    64-bit on Intel/AMD (ctranslate2). There is nothing to build them from on other machines."""
    env = env if env is not None else dict(os.environ)
    machine = (machine or "").lower()
    if system == "Darwin":
        intel = machine in ("x86_64", "i386", "amd64") and not translated
        needed = MIN_MACOS_INTEL if intel else MIN_MACOS_APPLE
        major, minor = _mac_version(mac_version)
        if major and (major, minor) < needed:
            nome = {13: "Ventura", 14: "Sonoma"}.get(needed[0], "")
            chip = "com processador Intel" if intel else "com chip Apple"
            return (f"este Mac {chip} está no macOS {major}.{minor}. A skill precisa do macOS {needed[0]} ({nome}) "
                    "ou mais novo. Atualize em Ajustes do Sistema > Geral > Atualização de Software e rode o "
                    "instalador de novo")
    if system == "Windows":
        arch = " ".join(str(env.get(k, "")) for k in ("PROCESSOR_ARCHITECTURE", "PROCESSOR_ARCHITEW6432")).upper()
        if "ARM64" in arch or machine in ("arm64", "aarch64"):
            return ("este Windows roda num processador ARM (como Snapdragon). A biblioteca de transcrição só existe "
                    "para Windows 64 bits com processador Intel ou AMD")
    return None


def sync_failure_hint(output: str) -> str:
    low = (output or "").lower()
    if any(m in low for m in BLOCKED_MARKERS):
        return ("O Windows bloqueou um programa sem assinatura (Controle Inteligente de Aplicativos ou política da "
                "empresa). Instale pelo instalador do EDIT IA PRO, que usa o Python oficial do python.org, e não "
                "desligue nada sem a decisão da pessoa.")
    if any(m in low for m in DENIED_MARKERS):
        return ("O app não deixou gravar numa pasta. No Codex, troque a permissão para \"Full access\" (Acesso "
                "total) e rode de novo; no Claude, aceite o pedido de permissão.")
    if any(m in low for m in UNSUPPORTED_MARKERS):
        return ("Uma biblioteca não tem versão para este computador. A skill funciona em Mac com chip Apple no macOS "
                "13 ou mais novo, em Mac Intel no macOS 14 ou mais novo e em Windows 64 bits (Intel ou AMD).")
    if any(m in low for m in NETWORK_MARKERS):
        return ("Parece problema de internet. Confira a conexão e rode o instalador de novo (no Codex, pode ser a "
                "permissão: troque para \"Full access\").")
    return "Veja a mensagem acima. Se não entender, mande essa mensagem para quem te passou a skill."


# ------------------------------------------------------------------ install modes

class InstallError(Exception):
    pass


def _same_file(a: Path, b: Path) -> bool:
    try:
        return a.read_bytes() == b.read_bytes()
    except OSError:
        return False


def rescue_env(leftover: Path, dest: Path) -> str | None:
    """Before a leftover folder of a failed install is deleted, keep any .env (API keys) it holds."""
    env = leftover / ".env"
    if is_link(leftover) or not env.is_file():
        return None
    target = dest / ".env"
    if dest.is_dir() and not is_link(dest) and not target.exists():
        shutil.copy2(str(env), str(target))
        return f"recuperei o .env que tinha ficado em {leftover.name}"
    if target.exists() and _same_file(env, target):
        return None
    backup = dest.parent / ENV_BACKUP
    shutil.copy2(str(env), str(backup))
    return f"guardei um .env antigo em {backup}"


def install_copy(src: Path, dest: Path, dry_run: bool) -> str:
    """Copy src into dest, keeping dest/.env and dest/.venv. Returns a short PT-BR note.

    The .env is copied (never moved) and .venv moves last, so a failure at any step leaves the old install
    with its keys; the next run rescues anything a failed run left behind."""
    if dest.exists() and not is_link(dest) and same_path(src, dest):
        return "esta já é a pasta instalada, nada para copiar"
    parent = dest.parent
    staging = parent / f".{SKILL_NAME}.installing"
    old = parent / f".{SKILL_NAME}.old"
    kept = []
    if dest.exists() and not is_link(dest):
        kept = [name for name in PRESERVE_NAMES if (dest / name).exists()]
    if dry_run:
        n = count_files(src)
        note = f"copiaria {n} arquivos"
        if is_link(dest):
            note += " (troca o atalho do modo --dev por uma cópia)"
        elif dest.exists():
            note += " (atualiza a instalação que já existe)"
        if kept:
            note += "; mantém " + ", ".join(kept)
        return note
    notes: list[str] = []
    moved: list[str] = []
    try:
        parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists() and not is_link(dest) and old.is_dir() and looks_like_skill(old):
            os.replace(str(old), str(dest))  # a run died between the two renames: put the old install back
            notes.append("restaurei a instalação anterior")
            kept = [name for name in PRESERVE_NAMES if (dest / name).exists()]
        for leftover in (staging, old):
            if is_link(leftover):
                remove_link(leftover)
            elif leftover.exists():
                rescued = rescue_env(leftover, dest)
                if rescued:
                    notes.append(rescued)
                rmtree(leftover)
        shutil.copytree(str(src), str(staging), ignore=ignore_for(src))
        if is_link(dest):
            remove_link(dest)
            os.replace(str(staging), str(dest))
        elif dest.exists():
            if ".env" in kept:
                shutil.copy2(str(dest / ".env"), str(staging / ".env"))
            if ".venv" in kept:
                os.replace(str(dest / ".venv"), str(staging / ".venv"))
                moved.append(".venv")
            os.replace(str(dest), str(old))
            try:
                os.replace(str(staging), str(dest))
            except OSError:
                os.replace(str(old), str(dest))
                raise
            rmtree(old)
        else:
            os.replace(str(staging), str(dest))
    except OSError as exc:
        for name in moved:  # give the old install its .venv back
            try:
                if dest.is_dir() and not (dest / name).exists() and (staging / name).exists():
                    os.replace(str(staging / name), str(dest / name))
            except OSError:
                pass
        hint = ""
        if os.name == "nt":
            hint = " Feche o Claude Code, o Codex e o preview (se estiverem abertos) e rode de novo."
        env_note = " Seu .env continua na instalação anterior." if (dest / ".env").exists() else ""
        raise InstallError(f"não consegui copiar para {dest}: {exc}.{env_note}{hint}")
    note = "copiado"
    if kept:
        note += " (mantive " + ", ".join(kept) + " da instalação anterior)"
    if notes:
        note += "; " + "; ".join(notes)
    return note


def make_dir_link(src: Path, dest: Path) -> None:
    try:
        os.symlink(str(src), str(dest), target_is_directory=True)
        return
    except OSError as exc:
        if os.name != "nt":
            raise InstallError(f"não consegui criar o atalho {dest}: {exc}")
        first_error = exc
    try:  # Windows without symlink permission: a directory junction works the same here
        import _winapi  # type: ignore[import-not-found]

        _winapi.CreateJunction(str(src), str(dest))
    except (ImportError, AttributeError, OSError):
        raise InstallError(
            f"não consegui criar o atalho {dest} ({first_error}). No Windows, ative o Modo de "
            "Desenvolvedor ou instale sem --dev.")


def install_dev(src: Path, dest: Path, dry_run: bool) -> str:
    """Make dest a link to src (edits in src show up right away)."""
    if is_link(dest) and same_path(src, dest):
        return "atalho já aponta para esta pasta"
    if dest.exists() and not is_link(dest) and same_path(src, dest):
        return "esta já é a pasta do projeto, nada a fazer"
    if dry_run:
        if is_link(dest):
            return f"trocaria o atalho para apontar para {src}"
        if dest.exists():
            extra = ""
            if (dest / ".env").exists() and not (src / ".env").exists():
                extra = " (o .env de lá seria copiado para cá)"
            elif (dest / ".env").exists() and not _same_file(dest / ".env", src / ".env"):
                extra = f" (o .env de lá seria guardado em {dest.parent / ENV_BACKUP})"
            return f"trocaria a cópia instalada por um atalho para {src}{extra}"
        return f"criaria um atalho para {src}"
    parent = dest.parent
    note = "atalho criado"
    try:
        parent.mkdir(parents=True, exist_ok=True)
        if is_link(dest):
            remove_link(dest)
        elif dest.exists():
            if (dest / ".env").exists() and not (src / ".env").exists():
                shutil.copy2(str(dest / ".env"), str(src / ".env"))
                note += " (o .env da cópia antiga foi copiado para esta pasta)"
            elif (dest / ".env").exists() and not _same_file(dest / ".env", src / ".env"):
                shutil.copy2(str(dest / ".env"), str(parent / ENV_BACKUP))
                note += f" (o .env da cópia antiga era diferente: guardei em {parent / ENV_BACKUP})"
            old = parent / f".{SKILL_NAME}.old"
            if old.exists():
                rmtree(old)
            os.replace(str(dest), str(old))
            rmtree(old)
    except OSError as exc:
        raise InstallError(f"não consegui preparar {dest}: {exc}")
    make_dir_link(src, dest)
    return note


# ------------------------------------------------------------------ checks

def find_uv() -> str | None:
    found = shutil.which("uv")
    if found:
        return found
    home = home_dir()
    exe = "uv.exe" if os.name == "nt" else "uv"
    candidates = [home / ".local" / "bin" / exe, home / ".cargo" / "bin" / exe,
                  Path("/opt/homebrew/bin/uv"), Path("/usr/local/bin/uv")]
    if os.environ.get("LOCALAPPDATA"):
        candidates.append(Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "WinGet" / "Links" / exe)
    for cand in candidates:
        if cand.is_file():
            return str(cand)
    return None


def install_hint(tool: str) -> str:
    system = platform.system()
    if system == "Darwin":
        return {"uv": "brew install uv", "ffmpeg": "brew install ffmpeg"}[tool]
    if system == "Windows":
        return {"uv": "winget install astral-sh.uv", "ffmpeg": "winget install Gyan.FFmpeg"}[tool]
    return {"uv": "curl -LsSf https://astral.sh/uv/install.sh | sh",
            "ffmpeg": "instale o ffmpeg pelo gerenciador de pacotes do sistema"}[tool]


def _path_local() -> None:
    """Põe ~/.editor-video/bin (e o Node baixado pelo instalador do EDIT IA PRO) na frente do PATH."""
    base = home_dir() / ".editor-video"
    for pasta in (base / "node" / "bin", base / "node", base / "bin"):
        if pasta.is_dir() and str(pasta) not in os.environ.get("PATH", "").split(os.pathsep):
            os.environ["PATH"] = str(pasta) + os.pathsep + os.environ.get("PATH", "")


def ffmpeg_status() -> tuple[bool, str]:
    _path_local()
    missing = [name for name in ("ffmpeg", "ffprobe") if not shutil.which(name)]
    if missing:
        return False, " e ".join(missing) + " não encontrado"
    try:
        out = subprocess.run(["ffmpeg", "-hide_banner", "-version"], capture_output=True, text=True,
                             timeout=20).stdout
        first = (out.splitlines() or [""])[0]
        version = first.split()[2] if first.startswith("ffmpeg version") and len(first.split()) > 2 else "ok"
        return True, f"versão {version}"
    except (OSError, subprocess.SubprocessError):
        return True, "encontrado"


def run_uv_sync(uv: str, project: Path) -> tuple[bool, str]:
    """Run `uv sync`, showing its output as it comes, and return (ok, output) to explain a failure."""
    env = dict(os.environ)
    for key in ("VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT", "CONDA_PREFIX"):
        env.pop(key, None)
    lines: list[str] = []
    try:
        proc = subprocess.Popen([uv, "sync"], cwd=str(project), env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        assert proc.stdout is not None
        for line in proc.stdout:
            lines.append(line)
            print(line, end="", flush=True)
        proc.wait()
    except OSError as exc:
        say(f"  erro ao rodar o uv: {exc}")
        return False, str(exc)
    return proc.returncode == 0, "".join(lines)


# ------------------------------------------------------------------ main

def parse_args(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        prog="install.py",
        description="Instala a skill editor-video no Claude Code e/ou no Codex.")
    ap.add_argument("--dest", action="append", default=[], metavar="PASTA",
                    help="instala nesta pasta (pode repetir). Sem isso, usa ~/.claude/skills e ~/.codex/skills")
    ap.add_argument("--dev", action="store_true",
                    help="cria um atalho para esta pasta em vez de copiar (para quem desenvolve a skill)")
    ap.add_argument("--dry-run", action="store_true", help="só mostra o que faria, sem mudar nada")
    ap.add_argument("--no-sync", action="store_true", help="não roda o uv sync")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    setup_console()
    args = parse_args(argv)
    if sys.version_info < MIN_PYTHON:
        say(f"Este instalador precisa de Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} ou mais novo. "
            "Rode assim: uv run --no-project python install.py")
        return 1
    if not (SOURCE / "SKILL.md").is_file() or not (SOURCE / "helpers").is_dir():
        say(f"Erro: a pasta {SOURCE} não parece a do editor-video (falta SKILL.md ou helpers/).")
        return 1

    if args.dest:
        targets = []
        for d in args.dest:
            p = Path(d).expanduser().absolute()
            if p.name == "skills":  # the skills folder itself: install inside it
                p = p / SKILL_NAME
            targets.append(("Pasta escolhida", p))
    else:
        targets = detect_targets()
    if not targets:
        say("Não achei o Claude Code (pasta ~/.claude) nem o Codex (pasta ~/.codex) neste computador.")
        say("Abra o Claude Code ou o Codex pelo menos uma vez e rode o instalador de novo.")
        say("Ou escolha a pasta na mão: install.py --dest CAMINHO/skills/editor-video")
        return 1

    problem = platform_problem(platform.system(), platform.machine(), platform.mac_ver()[0],
                               translated=platform.system() == "Darwin" and rosetta_on_apple_silicon())
    if problem:
        say(f"Este computador não é compatível: {problem}.")
        say("Nada foi instalado.")
        return 1

    mode = "atalho (--dev)" if args.dev else "cópia"
    say(f"editor-video: instalando a partir de {SOURCE}")
    say(f"Modo: {mode}{' · simulação (--dry-run), nada será alterado' if args.dry_run else ''}")
    say("")

    results = []
    failed = False
    seen: list[Path] = []
    for label, dest in targets:
        if any(same_path(dest, s) and dest.exists() for s in seen):
            say(f"- {label}: {dest} (mesma pasta de antes, pulando)")
            continue
        seen.append(dest)
        problem = dest_problem(SOURCE, dest)
        if problem:
            say(f"- {label}: {dest}")
            say(f"  ERRO: {problem}. Nada foi alterado nessa pasta.")
            results.append((label, dest, False))
            failed = True
            continue
        try:
            if args.dev:
                note = install_dev(SOURCE, dest, args.dry_run)
            else:
                note = install_copy(SOURCE, dest, args.dry_run)
            say(f"- {label}: {dest}")
            say(f"  {note}")
            results.append((label, dest, True))
        except InstallError as exc:
            say(f"- {label}: {dest}")
            say(f"  ERRO: {exc}")
            results.append((label, dest, False))
            failed = True

    installed = [dest for _, dest, ok in results if ok]

    # dependencies
    sync_state = "pulado"
    uv = find_uv()
    say("")
    if args.no_sync:
        say("Dependências: uv sync pulado (--no-sync).")
    elif not installed:
        sync_state = "sem pasta instalada"
    elif uv is None:
        sync_state = "sem uv"
        say("Dependências: o uv não foi encontrado, então não instalei as bibliotecas.")
        say(f"  Instale o uv com:  {install_hint('uv')}")
        say("  Feche e abra o terminal de novo e rode este instalador outra vez.")
        failed = True
    else:
        projects: list[Path] = []
        for dest in installed:
            project = SOURCE if args.dev else dest
            if not any(same_path(project, p) for p in projects):
                projects.append(project)
        if args.dry_run:
            for project in projects:
                say(f"Dependências: rodaria 'uv sync' em {project}")
            sync_state = "simulado"
        else:
            sync_state = "ok"
            for project in projects:
                say(f"Instalando as dependências em {project}")
                say("  (na primeira vez pode levar alguns minutos)")
                ok, output = run_uv_sync(uv, project)
                if ok:
                    say("  dependências ok")
                else:
                    say(f"  ERRO: o 'uv sync' falhou. {sync_failure_hint(output)}")
                    sync_state = "falhou"
                    failed = True

    ff_ok, ff_note = ffmpeg_status()
    internal = internal_sounds(SOURCE)

    # summary
    say("")
    say("Resumo")
    for label, dest, ok in results:
        say(f"  {'ok   ' if ok else 'ERRO '} {label}: {dest}")
    if not args.no_sync:
        say(f"  {'ok   ' if sync_state in ('ok', 'simulado') else 'falta'} dependências (uv sync): {sync_state}")
    say(f"  {'ok   ' if ff_ok else 'falta'} ffmpeg: {ff_note}")
    if not ff_ok:
        say(f"        Instale com:  {install_hint('ffmpeg')}  e depois feche e abra o terminal.")
        failed = True
    lib = library_dir()
    tracks = library_track_count(lib)
    if tracks is not None:
        label = "trilha" if tracks == 1 else "trilhas"
        say(f"  ok    biblioteca de trilhas: {tracks} {label} em {lib} (fica fora da skill e não foi mexida)")

    if internal:
        say("")
        say(f"Aviso: esta pasta tem efeitos sonoros só para uso interno da SHK ({', '.join(internal)}).")
        say("  Não entregue esta pasta a quem compra a skill. O pacote de venda sai com:")
        say("  uv run --no-project python empacotar.py")

    say("")
    if args.dry_run:
        say("Simulação concluída. Rode sem --dry-run para instalar.")
        return 0 if all(ok for _, _, ok in results) else 1
    if failed:
        say("Falta pouco: resolva os itens marcados acima e rode o instalador de novo.")
        return 1
    say("Pronto! Feche e abra o Claude Code ou o Codex para a skill aparecer.")
    say("Depois abra a pasta dos seus vídeos e peça, por exemplo: \"edita os vídeos dessa pasta\".")
    say("A primeira transcrição baixa o modelo de voz (cerca de 1,6 GB), só uma vez.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
