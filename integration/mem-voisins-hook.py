#!/usr/bin/env python3
"""Hook PostToolUse (Write, Edit) de Claude Code, sur une note de mémoire :
- Write : une note neuve qui redit une note existante est signalée à l'agent, qui complète plutôt l'existante
  (mem voisins).
- Write et Edit : si d'autres notes citent la note écrite ([[nom]], [titre](x.md), remplace:), l'agent les voit
  (mem liens), pour vérifier qu'elles restent justes après son changement. Une fois par note et par session :
  une note qu'on retouche dix fois ne répète pas la liste.

Seulement pour un .md d'un dossier mémoire de Claude Code (…/.claude/projects/<projet>/memory/), hors
archive/ et MEMORY.md. Silencieux s'il n'y a rien à dire, ou si mem échoue (Ollama absent, numpy absent,
délai dépassé) : le hook ne bloque jamais l'écriture, il prévient (code 2 = message montré à l'agent).
Réglage : ~/.claude/settings.json, "PostToolUse": [{"matcher": "Edit|Write", "hooks": [{"type": "command",
"command": "python3 ~/.claude/hooks/mem-voisins.py"}]}].
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

DELAI = 60  # secondes : réindexer la note neuve demande ses vecteurs à Ollama
DELAI_LIENS = 10  # mem liens lit les notes, sans index ni modèle (~0,3 s)
VUES = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "mem-voisins"  # notes déjà montrées
VUES_JOURS = 7  # fichiers de session plus vieux : effacés
CITEE_PAR = re.compile(r"^(?:Citée par|Cited by) \((\d+)\)", re.M)
REMPLACEE_PAR = re.compile(r"^(?:Remplacée par :|Replaced by:) (.+)$", re.M)


def en_francais() -> bool:
    """Même règle que mem : MEM_LANG, sinon la locale (LC_ALL, LC_MESSAGES, LANG) ; anglais par défaut."""
    choix = os.environ.get("MEM_LANG", "").strip().lower()[:2]
    if choix in ("fr", "en"):
        return choix == "fr"
    for var in ("LC_ALL", "LC_MESSAGES", "LANG"):
        if os.environ.get(var):
            return os.environ[var].lower().startswith("fr")
    return False


def racine_memoire(chemin: Path) -> Path | None:
    parties = chemin.parts
    for i in range(len(parties) - 1, 2, -1):
        if parties[i] == "memory" and parties[i - 2] == "projects" and parties[i - 3] == ".claude":
            return Path(*parties[: i + 1])
    return None


def deja_vue(session: str, cle: str) -> bool:
    """Vrai si la liste de cette note a déjà été montrée dans cette session ; sinon la note comme vue (appelé
    seulement quand il y a une liste à montrer). En cas d'erreur d'écriture : faux (mieux vaut répéter la liste
    que la taire)."""
    if not re.fullmatch(r"[\w-]{1,100}", session or ""):
        return False  # sans identifiant de session sûr : pas de mémoire, la liste sort à chaque fois
    try:
        VUES.mkdir(mode=0o700, parents=True, exist_ok=True)
        limite = time.time() - VUES_JOURS * 86400
        for f in VUES.glob("liens-*.txt"):
            if f.stat().st_mtime < limite:
                f.unlink(missing_ok=True)
        fichier = VUES / f"liens-{session}.txt"
        vues = set(fichier.read_text(encoding="utf-8").splitlines()) if fichier.exists() else set()
        if cle in vues:
            return True
        with fichier.open("a", encoding="utf-8") as f:
            f.write(cle + "\n")
    except OSError:
        return False
    return False


def voisins(mem: str, racine: Path, rel: str, fr: bool) -> str | None:
    try:
        r = subprocess.run([mem, "--dossier", str(racine), "voisins", rel], capture_output=True, text=True,
                           timeout=DELAI, env={**os.environ, "MEM_RECLASSER": "0"})
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 1 or not r.stdout.strip():
        return None
    if fr:
        return (f"mem : la note {rel} ressemble à des notes existantes :\n{r.stdout.rstrip()}\n"
                "Si elle redit l'une d'elles : reporte ce qu'elle apporte dans la note existante, puis retire celle-ci "
                "(et sa ligne de MEMORY.md). Si le sujet est vraiment autre, garde-la.")
    return (f"mem: the note {rel} looks like existing notes:\n{r.stdout.rstrip()}\n"
            "If it repeats one of them: move what it adds into the existing note, then remove this one "
            "(and its line in MEMORY.md). If the subject really is different, keep it.")


def liens(mem: str, racine: Path, rel: str, fr: bool) -> str | None:
    try:
        r = subprocess.run([mem, "--dossier", str(racine), "liens", rel], capture_output=True, text=True,
                           timeout=DELAI_LIENS, env={**os.environ, "MEM_LANG": "fr" if fr else "en"})
    except (OSError, subprocess.TimeoutExpired):
        return None
    m = CITEE_PAR.search(r.stdout) if r.returncode == 0 else None
    if not m:
        return None  # mem en échec, ou trop ancien (sans « liens ») : rien à dire
    rp = REMPLACEE_PAR.search(r.stdout)
    n = int(m.group(1)) + (len(rp.group(1).split(", ")) if rp else 0)  # citée par + remplacée par
    if not n:
        return None  # personne ne la cite ni ne la remplace : rien à vérifier
    if fr:
        return (f"mem : {n} note(s) citent ou remplacent {rel}. Après ton changement, vérifie qu'elles restent justes "
                f"(une fois par session pour cette note) :\n{r.stdout.rstrip()}")
    return (f"mem: {n} note(s) cite or replace {rel}. After your change, check that they are still right "
            f"(once per session for this note):\n{r.stdout.rstrip()}")


def main() -> int:
    try:
        entree = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(entree, dict):
        return 0
    outil = entree.get("tool_name") or "Write"
    chemin = (entree.get("tool_input") or {}).get("file_path") or ""
    if outil not in ("Write", "Edit") or not isinstance(chemin, str) or not chemin.endswith(".md"):
        return 0
    chemin = Path(chemin).expanduser().resolve()
    racine = racine_memoire(chemin)
    if racine is None:
        return 0
    rel = chemin.relative_to(racine).as_posix()
    if rel.startswith("archive/") or chemin.name == "MEMORY.md":
        return 0
    mem = shutil.which("mem") or str(Path.home() / ".local" / "bin" / "mem")
    fr = en_francais()
    messages = []
    if outil == "Write":
        messages.append(voisins(mem, racine, rel, fr))
    message_liens = liens(mem, racine, rel, fr)  # à chaque fois (~0,3 s) : une note citée plus tard est vue
    if message_liens and not deja_vue(str(entree.get("session_id") or ""), str(chemin)):
        messages.append(message_liens)
    messages = [m for m in messages if m]
    if not messages:
        return 0
    print("\n\n".join(messages), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
