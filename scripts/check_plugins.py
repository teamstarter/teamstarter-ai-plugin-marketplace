#!/usr/bin/env python3
"""
Vérifie et empaquette les plugins du marketplace Teamstarter.

Usage, depuis la racine du dépôt :
    python3 scripts/check_plugins.py              # vérifie tout, code retour 1 si erreur
    python3 scripts/check_plugins.py --sync       # recopie fichiers partagés et chatgpt/, vérifie
    python3 scripts/check_plugins.py --package    # vérifie, puis écrit les zips dans dist/

Vérifie :
  - .claude-plugin/marketplace.json : name, owner.name, plugins[].name et source ;
  - chaque plugin : .claude-plugin/plugin.json (name = nom du marketplace, sans mcpServers),
    .mcp.json (serveur http avec url), ni dossier bin/ (refusé par claude.ai) ni hooks/ (pas de
    hook pour l'instant) ;
  - chaque skill : frontmatter limité aux clés du format agentskills.io, name = dossier, format
    ts-domaine-verbe-objet, 64 caractères au plus, description de 1024 caractères au plus et sans
    chevron, fichiers references/ et scripts/ cités qui existent ;
  - les copies des fichiers partagés (SHARED) identiques à leur source ;
  - chatgpt/ identique au marketplace, sans les fichiers MCP (voir CHATGPT_DIR) ;
  - le paquet Microsoft 365 Copilot de chaque plugin qui a un dossier copilot/<plugin>/ (voir
    COPILOT_DIR) : manifeste, icônes, skills de 30 000 caractères au plus, connecteurs ;
  - un nom de skill dans un seul plugin, sauf les variantes des deux plugins de cartographie
    (VARIANT_PLUGINS), qui ne s'installent pas ensemble.

--package écrit dans dist/ :
  - <plugin>.zip : le plugin, à téléverser dans claude.ai (Personnaliser > Plugins > Ajouter) ;
  - chatgpt/<plugin>.zip : le plugin sans .mcp.json, à téléverser dans un workspace ChatGPT ;
  - skills/<plugin>/<skill>.zip : chaque skill seul, dossier du skill à la racine du zip, à
    téléverser comme skill dans claude.ai ou ChatGPT ; rangé par plugin, parce que les deux
    plugins de cartographie ont des skills de même nom ;
  - copilot/<plugin>.zip : le paquet d'app Microsoft 365 du plugin (manifest.json, icônes,
    skills), à téléverser dans Copilot Cowork ou dans le centre d'administration Microsoft 365 ;
  - copilot/skills/<plugin>/<skill>.zip : chaque skill seul, SKILL.md à la racine du zip, à
    téléverser comme skill dans Copilot.

Stdlib uniquement.
"""

import json
import re
import shutil
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Source -> copies. Un skill doit rester autonome (téléversé seul dans claude.ai ou ChatGPT) :
# un fichier utile à plusieurs skills est copié dans chacun, et modifié seulement à la source.
SHARED = {
    "teamstarter-core/skills/ts-general-creer-projet/references/regles-api.md": [
        "teamstarter-core/skills/ts-general-lister-projets/references/regles-api.md",
        "teamstarter-core/skills/ts-general-creer-skill/references/regles-api.md",
        "teamstarter-core/skills/ts-general-lister-idees-automatisation/references/regles-api.md",
        "teamstarter-core/skills/ts-general-declarer-blocage/references/regles-api.md",
    ],
    "teamstarter-core/skills/ts-general-creer-projet/references/questions-structuration.md": [
        "teamstarter-core/skills/ts-general-creer-skill/references/questions-structuration.md",
    ],
    "teamstarter-core/skills/ts-general-creer-projet/references/type-automatisation-ia.md": [
        "teamstarter-core/skills/ts-general-creer-skill/references/type-automatisation-ia.md",
    ],
    "teamstarter-core/skills/ts-general-creer-projet/references/fiche-projet.md": [
        "teamstarter-core/skills/ts-general-creer-skill/references/fiche-projet.md",
    ],
    "teamstarter-core/skills/ts-general-creer-projet/scripts/tiptap.py": [
        "teamstarter-core/skills/ts-general-creer-skill/scripts/tiptap.py",
    ],
    # Skills deslop : leur source est dans le dépôt teamstarter (package_rpt_skill.py), qui copie
    # le script d'écriture et ses listes dans le skill des decks ; la copie se vérifie ici aussi.
    "teamstarter-core/skills/ts-general-deslop-writing/scripts/check_writing.py": [
        "teamstarter-core/skills/ts-general-deslop-slides/scripts/check_writing.py",
    ],
    "teamstarter-core/skills/ts-general-deslop-writing/references/fr.md": [
        "teamstarter-core/skills/ts-general-deslop-slides/references/fr.md",
    ],
    "teamstarter-core/skills/ts-general-deslop-writing/references/en.md": [
        "teamstarter-core/skills/ts-general-deslop-slides/references/en.md",
    ],
}

# Les deux plugins de cartographie portent les mêmes skills, chacun dans sa variante : en fichiers
# (standalone) ou dans la Cartographie de la plateforme, par le connecteur (saas). Leur source est
# dans le dépôt teamstarter (package_rpt_skill.py, PLUGINS). Une organisation installe l'un ou
# l'autre ; un autre plugin ne reprend aucun de leurs skills.
VARIANT_PLUGINS = {"teamstarter-cartography-standalone", "teamstarter-cartography-saas"}

# ChatGPT marque « Desktop only » un plugin importé qui déclare un serveur MCP (.mcp.json,
# mcp.json), même distant, et ce plugin ne tourne ni sur le web ni dans l'app mobile (aide OpenAI
# « Importing and syncing plugin marketplaces from GitHub »). Claude trouve le connecteur dans
# .mcp.json.
# chatgpt/ est donc le même marketplace sans ces fichiers, importé dans ChatGPT avec le chemin
# « chatgpt » ; le connecteur s'y ajoute comme app du workspace. --sync l'écrit ; seul son
# README.md s'écrit à la main.
CHATGPT_DIR = ROOT / "chatgpt"
CHATGPT_EXCLUDED = {".mcp.json", "mcp.json"}
CHATGPT_HANDWRITTEN = {"README.md"}
CHATGPT_NOTE = (
    " Version pour ChatGPT : sans déclaration de serveur MCP, pour que le plugin tourne aussi sur"
    " le web et dans l'app mobile ; le connecteur Teamstarter s'ajoute comme app du workspace."
)

# Microsoft 365 Copilot (Cowork) n'importe pas un marketplace depuis GitHub et ne lit pas
# .claude-plugin/ : il prend un paquet d'app Microsoft 365, un zip avec à sa racine manifest.json,
# color.png, outline.png et skills/ (doc Microsoft « Build plugins for Copilot Cowork », partie
# « Assemble a package by hand »). copilot/<plugin>/ porte la partie du manifeste écrite à la
# main (id, éditeur, noms, description courte, couleur, nom et description des connecteurs) et
# les deux icônes ; le script y ajoute la version (plugin.json), la description longue
# (marketplace.json), les skills et l'adresse des connecteurs (.mcp.json). Un plugin sans dossier
# copilot/<plugin>/ n'a pas de paquet Copilot. --package écrit les paquets ; rien n'est versionné
# hors de copilot/.
COPILOT_DIR = ROOT / "copilot"
COPILOT_HANDWRITTEN = {"README.md"}
# En 1.29 un connecteur se déclare par sa seule adresse ; en 1.28 il lui faut un fichier de tools.
COPILOT_MANIFEST_VERSION = "1.29"
COPILOT_SCHEMA = (
    "https://developer.microsoft.com/json-schemas/teams/v"
    f"{COPILOT_MANIFEST_VERSION}/MicrosoftTeams.schema.json"
)
# Clés de copilot/<plugin>/manifest.json ; le schéma refuse toute clé qu'il ne définit pas.
COPILOT_TEMPLATE_KEYS = {
    "id", "developer", "name", "description", "icons", "accentColor", "agentConnectors",
}
COPILOT_ICONS = {"color": 192, "outline": 32}  # côté en pixels
# « Skill instructions must not exceed 30000 characters. » : refus de Copilot à l'import d'un
# skill ; la doc ne donne pas ce chiffre.
COPILOT_SKILL_MAX = 30000
COPILOT_MAX_SKILLS, COPILOT_MAX_CONNECTORS = 20, 10
COPILOT_MAX_COMPANIONS = 20
COPILOT_MAX_COMPANION_BYTES, COPILOT_MAX_COMPANIONS_BYTES = 5 * 2**20, 10 * 2**20
COPILOT_SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9_ !-][A-Za-z0-9._ !-]*$")
COPILOT_RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL"} | {
    f"{device}{number}" for device in ("COM", "LPT") for number in range(1, 10)
}
GUID_RE = re.compile(r"^[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$")
# Un SKILL.md au-dessus de COPILOT_SKILL_MAX est découpé dans le paquet Copilot seulement : la
# source, que Claude et ChatGPT lisent, ne change pas. Chaque partie va du titre « from » au titre
# de la partie suivante, la dernière jusqu'au titre « until », et part mot pour mot dans le
# fichier « file » ; « stub » prend leur place dans SKILL.md, et « resources » s'ajoute en tête
# de la liste qui suit le titre « resources_under ». Un titre introuvable est une erreur.
COPILOT_SPLITS = {
    "ts-general-creer-skill": {
        "parts": [
            {
                "file": "references/etapes-1-a-4.md",
                "from": "## Étape 1 — Comprendre la tâche",
                "title": "étapes 1 à 4",
                "scope": "1 à 4 ; les étapes 5 à 8 sont dans `references/etapes-5-a-8.md`",
            },
            {
                "file": "references/etapes-5-a-8.md",
                "from": "## Étape 5 — Construire et tester le skill",
                "title": "étapes 5 à 8",
                "scope": "5 à 8 ; les étapes 1 à 4 sont dans `references/etapes-1-a-4.md`",
            },
        ],
        "until": "## Reprise (R)",
        "header": [
            "# Créer un skill avec Teamstarter : {title}",
            "",
            "Suite de `SKILL.md` : le détail des étapes {scope}.",
            "",
            "Les « Règles de la conversation », le « Préambule », la reprise (R) et les",
            "« Garde-fous » sont dans `SKILL.md` et valent pour chaque étape. Les chemins",
            "`references/`, `scripts/` et `assets/` cités ici partent du dossier du skill.",
            "",
        ],
        "stub": [
            "## Étapes 1 à 8",
            "",
            "Le détail des étapes est dans deux fichiers. Lire en entier celui d'une étape",
            "avant de l'exécuter ; la vue d'ensemble ne suffit pas à en exécuter une.",
            "",
            "- `references/etapes-1-a-4.md` : comprendre la tâche (1), structurer le skill dans",
            "  Teamstarter (2), fiche et audit (3), validation puis prompt de création (4).",
            "- `references/etapes-5-a-8.md` : construire et tester le skill (5), revue sur le",
            "  schéma et un essai (6), enregistrer dans Teamstarter puis installer (7), première",
            "  exécution en conditions réelles (8).",
            "",
            "Les « Règles de la conversation », le « Préambule » et les « Garde-fous » de",
            "ce fichier valent pour chaque étape.",
            "",
        ],
        "resources_under": "## Ressources",
        "resources": [
            "- `references/etapes-1-a-4.md` et `references/etapes-5-a-8.md` — le détail des",
            "  étapes 1 à 8 ; à lire avant d'exécuter une étape.",
        ],
    },
}

ALLOWED_FRONTMATTER_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
SKILL_NAME_RE = re.compile(r"^ts-[a-z0-9]+(-[a-z0-9]+){2,}$")
LOCAL_FILE_RE = re.compile(r"`((?:references|scripts|assets)/[A-Za-z0-9_./-]+)`")
EXCLUDED_FROM_ZIP = {"__pycache__", ".DS_Store"}


def parse_frontmatter(text):
    """Renvoie (dict, corps) d'un SKILL.md ; valeurs repliées (>-, |) jointes par des espaces."""
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---", 4)
    if end == -1:
        return None, text
    block, body = text[4:end], text[end + 4 :]
    data, key = {}, None
    for line in block.splitlines():
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if match and not line.startswith(" "):
            key, value = match.group(1), match.group(2).strip()
            data[key] = "" if value in (">-", ">", "|", "|-") else value.strip("\"'")
        elif key and line.strip():
            data[key] = (data[key] + " " + line.strip()).strip()
    return data, body


def check_skill(skill_dir, errors):
    skill_md = skill_dir / "SKILL.md"
    where = skill_dir.relative_to(ROOT)
    if not skill_md.is_file():
        errors.append(f"{where} : SKILL.md manquant")
        return
    data, body = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    if data is None:
        errors.append(f"{where} : frontmatter absent ou mal fermé")
        return
    unknown = set(data) - ALLOWED_FRONTMATTER_KEYS
    if unknown:
        errors.append(f"{where} : clés de frontmatter refusées à l'import : {sorted(unknown)}")
    name, description = data.get("name", ""), data.get("description", "")
    if name != skill_dir.name:
        errors.append(f"{where} : name « {name} » différent du nom du dossier")
    if not SKILL_NAME_RE.match(name) or len(name) > 64:
        errors.append(f"{where} : name hors convention ts-domaine-verbe-objet (64 car. max)")
    if not description:
        errors.append(f"{where} : description vide")
    if len(description) > 1024:
        errors.append(f"{where} : description de {len(description)} caractères (1024 max)")
    if "<" in description or ">" in description:
        errors.append(f"{where} : chevron dans la description (refusé à l'import)")
    for cited in sorted(set(LOCAL_FILE_RE.findall(body))):
        if not (skill_dir / cited).exists():
            errors.append(f"{where} : fichier cité introuvable : {cited}")


def check_plugin(entry, marketplace_dir, errors):
    name, source = entry.get("name"), entry.get("source")
    if not name or not isinstance(source, str):
        errors.append(f"marketplace.json : entrée sans name ou source : {entry}")
        return None
    plugin_dir = (marketplace_dir / source).resolve()
    manifest = plugin_dir / ".claude-plugin" / "plugin.json"
    if not manifest.is_file():
        errors.append(f"{source} : .claude-plugin/plugin.json manquant")
        return None
    plugin = json.loads(manifest.read_text(encoding="utf-8"))
    if plugin.get("name") != name:
        errors.append(f"{source} : plugin.json name « {plugin.get('name')} » ≠ « {name} »")
    if "mcpServers" in plugin:
        errors.append(
            f"{source} : mcpServers dans plugin.json, que la copie chatgpt/ garderait (ChatGPT la"
            " marquerait Desktop only) : déclarer le connecteur dans .mcp.json"
        )
    for forbidden in ("bin", "hooks"):
        if (plugin_dir / forbidden).exists():
            errors.append(f"{source} : dossier {forbidden}/ présent")
    mcp = plugin_dir / ".mcp.json"
    if mcp.is_file():
        servers = json.loads(mcp.read_text(encoding="utf-8")).get("mcpServers", {})
        for server_name, server in servers.items():
            if server.get("type") != "http" or not server.get("url"):
                errors.append(f"{source} : serveur MCP {server_name} sans type http ni url")
    skills_dir = plugin_dir / "skills"
    for skill_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        check_skill(skill_dir, errors)
    return plugin_dir


def check_unique_skills(plugin_dirs, errors):
    """Un nom de skill dans un seul plugin, sauf entre les variantes de VARIANT_PLUGINS."""
    owners = {}
    for plugin_dir in plugin_dirs:
        for skill_dir in sorted(p for p in (plugin_dir / "skills").iterdir() if p.is_dir()):
            owners.setdefault(skill_dir.name, set()).add(plugin_dir.name)
    for skill, plugins in sorted(owners.items()):
        if len(plugins) > 1 and not plugins <= VARIANT_PLUGINS:
            errors.append(
                f"{skill} : dans plusieurs plugins ({', '.join(sorted(plugins))}) ; deux plugins"
                " installés ensemble livreraient deux skills de même nom"
            )


def check_shared(errors, sync):
    for source, copies in SHARED.items():
        source_path = ROOT / source
        if not source_path.is_file():
            errors.append(f"fichier partagé introuvable : {source}")
            continue
        for copy in copies:
            copy_path = ROOT / copy
            if sync:
                copy_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source_path, copy_path)
            elif not copy_path.is_file() or copy_path.read_bytes() != source_path.read_bytes():
                errors.append(f"{copy} diffère de {source} : lancer avec --sync")


def chatgpt_expected(marketplace, plugin_dirs):
    """Contenu attendu de chatgpt/ : chemin relatif -> octets (manifeste) ou Path (copie)."""
    copy = dict(marketplace, name=f"{marketplace.get('name', '')}-chatgpt")
    copy["metadata"] = dict(marketplace.get("metadata", {}))
    copy["metadata"]["description"] = copy["metadata"].get("description", "") + CHATGPT_NOTE
    manifest = json.dumps(copy, ensure_ascii=False, indent=2) + "\n"
    expected = {".claude-plugin/marketplace.json": manifest.encode()}
    for plugin_dir in plugin_dirs:
        for path in sorted(plugin_dir.rglob("*")):
            if (
                path.is_file()
                and not EXCLUDED_FROM_ZIP & set(path.parts)
                and path.name not in CHATGPT_EXCLUDED
            ):
                expected[path.relative_to(ROOT).as_posix()] = path
    return expected


def check_chatgpt(expected, errors, sync):
    actual = {}
    if CHATGPT_DIR.is_dir():
        for path in CHATGPT_DIR.rglob("*"):
            relative = path.relative_to(CHATGPT_DIR).as_posix()
            if path.is_file() and not EXCLUDED_FROM_ZIP & set(path.parts):
                if relative not in CHATGPT_HANDWRITTEN:
                    actual[relative] = path
    stale = sorted(set(actual) - set(expected))
    for relative, source in expected.items():
        content = source.read_bytes() if isinstance(source, Path) else source
        if relative not in actual or actual[relative].read_bytes() != content:
            stale.append(relative)
    if not sync:
        if stale:
            errors.append(
                f"chatgpt/ : {len(stale)} fichier(s) différent(s) du marketplace, dont"
                f" chatgpt/{sorted(stale)[0]} : lancer avec --sync"
            )
        return
    for relative in stale:
        target, source = CHATGPT_DIR / relative, expected.get(relative)
        if source is None:
            target.unlink()
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(source, Path):
            shutil.copy(source, target)
        else:
            target.write_bytes(source)
    for directory in sorted(CHATGPT_DIR.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if directory.is_dir() and not any(directory.iterdir()):
            directory.rmdir()


def copilot_split(skill, text, errors):
    """Découpe un SKILL.md selon COPILOT_SPLITS : {chemin dans le skill: texte}, ou None."""
    spec, lines = COPILOT_SPLITS[skill], text.split("\n")
    titles = [part["from"] for part in spec["parts"]] + [spec["until"], spec["resources_under"]]
    missing = [title for title in titles if lines.count(title) != 1]
    if missing:
        errors.append(
            f"copilot : {skill}, découpage impossible : titre « {missing[0]} » absent ou en"
            " double dans SKILL.md (voir COPILOT_SPLITS)"
        )
        return None
    cuts = [lines.index(title) for title in titles[:-1]]
    if cuts != sorted(cuts):
        errors.append(f"copilot : {skill}, découpage impossible : titres dans le désordre")
        return None
    for cut in cuts:
        if sum(1 for line in lines[:cut] if line.lstrip().startswith("```")) % 2:
            errors.append(f"copilot : {skill}, découpage dans un bloc de code, ligne {cut + 1}")
            return None
    files = {}
    for part, start, end in zip(spec["parts"], cuts, cuts[1:]):
        header = [line.format(title=part["title"], scope=part["scope"]) for line in spec["header"]]
        files[part["file"]] = "\n".join(header + lines[start:end]).rstrip("\n") + "\n"
    kept = lines[: cuts[0]] + spec["stub"] + lines[cuts[-1] :]
    under = kept.index(spec["resources_under"]) + 2
    kept[under:under] = spec["resources"]
    files["SKILL.md"] = "\n".join(kept)
    return files


def copilot_skill(skill_dir, errors):
    """Fichiers d'un skill tel que Copilot le reçoit : {chemin dans le skill: octets}."""
    files = {
        path.relative_to(skill_dir).as_posix(): path.read_bytes()
        for path in sorted(skill_dir.rglob("*"))
        if path.is_file() and not EXCLUDED_FROM_ZIP & set(path.parts)
    }
    name = skill_dir.name
    if name in COPILOT_SPLITS and "SKILL.md" in files:
        split = copilot_split(name, files["SKILL.md"].decode("utf-8"), errors)
        for relative, text in (split or {}).items():
            if relative != "SKILL.md" and relative in files:
                errors.append(f"copilot : {name}, {relative} existe déjà dans le skill")
            files[relative] = text.encode("utf-8")
    text = files.get("SKILL.md", b"").decode("utf-8")
    if len(text) > COPILOT_SKILL_MAX:
        errors.append(
            f"copilot : {name}, SKILL.md de {len(text)} caractères ({COPILOT_SKILL_MAX} au plus"
            " pour Copilot) : déplacer du texte dans references/, ou le déclarer dans"
            " COPILOT_SPLITS"
        )
    for cited in sorted(set(LOCAL_FILE_RE.findall(text))):
        if cited not in files and not (skill_dir / cited).is_dir():
            errors.append(f"copilot : {name}, fichier cité introuvable : {cited}")
    companions = {relative: data for relative, data in files.items() if relative != "SKILL.md"}
    sizes = [len(data) for data in companions.values()]
    if len(companions) > COPILOT_MAX_COMPANIONS:
        errors.append(
            f"copilot : {name}, {len(companions)} fichiers annexes"
            f" ({COPILOT_MAX_COMPANIONS} au plus)"
        )
    if any(size > COPILOT_MAX_COMPANION_BYTES for size in sizes):
        errors.append(f"copilot : {name}, un fichier annexe dépasse 5 Mo")
    if sum(sizes) > COPILOT_MAX_COMPANIONS_BYTES:
        errors.append(f"copilot : {name}, les fichiers annexes dépassent 10 Mo")
    for relative in companions:
        parts = relative.split("/")
        reserved = any(part.split(".")[0].upper() in COPILOT_RESERVED_NAMES for part in parts)
        if reserved or not all(COPILOT_SAFE_NAME_RE.match(part) for part in parts):
            errors.append(f"copilot : {name}, nom de fichier refusé par Copilot : {relative}")
    return files


def png_size(data):
    """(largeur, hauteur) d'un PNG, ou None."""
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])


def copilot_package(plugin_dir, entry, errors):
    """Paquet Copilot d'un plugin : {chemin dans le zip: octets}, ou None sans copilot/<plugin>/."""
    name = plugin_dir.name
    source_dir = COPILOT_DIR / name
    where = source_dir.relative_to(ROOT).as_posix()
    template_file = source_dir / "manifest.json"
    if not template_file.is_file():
        return None
    template = json.loads(template_file.read_text(encoding="utf-8"))
    unknown, absent = set(template) - COPILOT_TEMPLATE_KEYS, COPILOT_TEMPLATE_KEYS - set(template)
    if unknown or absent - {"agentConnectors"}:
        errors.append(
            f"{where}/manifest.json : clés attendues {sorted(COPILOT_TEMPLATE_KEYS)} ; en trop"
            f" {sorted(unknown)}, absentes {sorted(absent - {'agentConnectors'})}"
        )
        return None
    plugin = json.loads((plugin_dir / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    developer, names = template["developer"], template["name"]
    description = {
        "short": template["description"].get("short", ""),
        "full": entry.get("description", ""),
    }

    def limit(label, value, maximum):
        if not value or len(value) > maximum:
            errors.append(f"{where}/manifest.json : {label} vide ou de plus de {maximum} car.")

    if not GUID_RE.match(template["id"]):
        errors.append(f"{where}/manifest.json : id n'est pas un GUID")
    limit("developer.name", developer.get("name", ""), 32)
    for key in ("websiteUrl", "privacyUrl", "termsOfUseUrl"):
        if not re.match(r"^https?://", developer.get(key, "")):
            errors.append(f"{where}/manifest.json : developer.{key} n'est pas une adresse http(s)")
    limit("name.short", names.get("short", ""), 30)
    limit("name.full", names.get("full", ""), 100)
    limit("description.short", description["short"], 80)
    limit("la description du plugin dans marketplace.json", description["full"], 4000)
    if not re.match(r"^#[0-9a-fA-F]{6}$", template["accentColor"]):
        errors.append(f"{where}/manifest.json : accentColor n'est pas une couleur #RRGGBB")

    files = {}
    for icon, side in COPILOT_ICONS.items():
        icon_file = source_dir / template["icons"].get(icon, "")
        if not icon_file.is_file() or png_size(icon_file.read_bytes()) != (side, side):
            errors.append(f"{where} : icône {icon} absente, ou pas un PNG de {side} × {side}")
        else:
            files[icon_file.name] = icon_file.read_bytes()
    expected = set(COPILOT_HANDWRITTEN) | {"manifest.json"} | set(template["icons"].values())
    stray = sorted(p.name for p in source_dir.iterdir() if p.name not in expected)
    if stray:
        errors.append(f"{where} : fichiers qui ne vont pas dans le paquet : {stray}")

    skills = sorted(p for p in (plugin_dir / "skills").iterdir() if p.is_dir())
    if len(skills) > COPILOT_MAX_SKILLS:
        errors.append(
            f"copilot : {name}, {len(skills)} skills ({COPILOT_MAX_SKILLS} au plus par paquet)"
        )
    for skill_dir in skills:
        for relative, data in copilot_skill(skill_dir, errors).items():
            files[f"skills/{skill_dir.name}/{relative}"] = data

    mcp = plugin_dir / ".mcp.json"
    servers = {}
    if mcp.is_file():
        servers = json.loads(mcp.read_text(encoding="utf-8")).get("mcpServers", {})
    declared = {c.get("id"): c for c in template.get("agentConnectors", [])}
    if set(declared) != set(servers) or len(declared) != len(template.get("agentConnectors", [])):
        errors.append(
            f"{where}/manifest.json : agentConnectors {sorted(map(str, declared))} ne correspond"
            f" pas aux serveurs de .mcp.json {sorted(servers)}"
        )
    if len(declared) > COPILOT_MAX_CONNECTORS:
        errors.append(f"copilot : {name}, plus de {COPILOT_MAX_CONNECTORS} connecteurs")
    connectors = []
    for identifier, connector in declared.items():
        url = servers.get(identifier, {}).get("url", "")
        extra = set(connector) - {"id", "displayName", "description"}
        if extra or not connector.get("displayName"):
            errors.append(
                f"{where}/manifest.json : connecteur {identifier}, clés id, displayName et"
                " description seulement (l'adresse vient de .mcp.json)"
            )
        if not url.startswith("https://"):
            errors.append(
                f"copilot : {name}, connecteur {identifier} sans adresse https dans .mcp.json"
            )
        # Sans objet « authorization » : le serveur publie un point d'enregistrement dynamique de
        # client OAuth, et Cowork crée alors le client lui-même. Copilot Chat ne le fait pas : il
        # lui faut un client enregistré d'avance (authorization de type OAuthPluginVault).
        connectors.append(dict(connector, toolSource={"remoteMcpServer": {"mcpServerUrl": url}}))

    manifest = {
        "$schema": COPILOT_SCHEMA,
        "manifestVersion": COPILOT_MANIFEST_VERSION,
        "version": plugin.get("version", ""),
        "id": template["id"],
        "developer": developer,
        "name": names,
        "description": description,
        "icons": template["icons"],
        "accentColor": template["accentColor"],
        "agentSkills": [{"folder": f"./skills/{skill_dir.name}"} for skill_dir in skills],
    }
    if connectors:
        manifest["agentConnectors"] = connectors
    text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    files["manifest.json"] = text.encode("utf-8")
    return files


def check_copilot(marketplace, plugin_dirs, errors):
    """Paquets Copilot des plugins déclarés dans copilot/ : {plugin: {chemin: octets}}."""
    entries = {entry.get("name"): entry for entry in marketplace.get("plugins", [])}
    packages = {}
    for plugin_dir in plugin_dirs:
        files = copilot_package(plugin_dir, entries.get(plugin_dir.name, {}), errors)
        if files is not None:
            packages[plugin_dir.name] = files
    if COPILOT_DIR.is_dir():
        known = {plugin_dir.name for plugin_dir in plugin_dirs}
        for path in sorted(COPILOT_DIR.iterdir()):
            if path.is_dir() and path.name not in known:
                errors.append(f"copilot/{path.name} : aucun plugin de ce nom dans le marketplace")
    return packages


def zip_files(files, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for relative in sorted(files):
            archive.writestr(relative, files[relative])


def zip_dir(directory, target, prefix):
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(directory.rglob("*")):
            if path.is_file() and not EXCLUDED_FROM_ZIP & set(path.parts):
                archive.write(path, Path(prefix) / path.relative_to(directory))


def package(plugin_dirs, copilot):
    dist = ROOT / "dist"
    shutil.rmtree(dist, ignore_errors=True)
    (dist / "chatgpt").mkdir(parents=True)
    for plugin_dir in plugin_dirs:
        zip_dir(plugin_dir, dist / f"{plugin_dir.name}.zip", "")
        chatgpt_dir = CHATGPT_DIR / plugin_dir.relative_to(ROOT)
        zip_dir(chatgpt_dir, dist / "chatgpt" / f"{plugin_dir.name}.zip", "")
        skills_dist = dist / "skills" / plugin_dir.name
        skills_dist.mkdir(parents=True)
        for skill_dir in sorted(p for p in (plugin_dir / "skills").iterdir() if p.is_dir()):
            zip_dir(skill_dir, skills_dist / f"{skill_dir.name}.zip", skill_dir.name)
    for name, files in copilot.items():
        zip_files(files, dist / "copilot" / f"{name}.zip")
        for skill in sorted({r.split("/")[1] for r in files if r.startswith("skills/")}):
            prefix = f"skills/{skill}/"
            alone = {r[len(prefix) :]: data for r, data in files.items() if r.startswith(prefix)}
            zip_files(alone, dist / "copilot" / "skills" / name / f"{skill}.zip")
    for built in sorted(dist.rglob("*.zip")):
        print(f"écrit : {built.relative_to(ROOT)}")
    for plugin_dir in plugin_dirs:
        if plugin_dir.name not in copilot:
            name = plugin_dir.name
            print(f"copilot : pas de paquet pour {name} (pas de dossier copilot/{name}/)")
    for name, files in copilot.items():
        developer = json.loads(files["manifest.json"])["developer"]
        if developer["websiteUrl"] in (developer["privacyUrl"], developer["termsOfUseUrl"]):
            print(
                f"copilot : {name}, privacyUrl ou termsOfUseUrl pointe sur l'adresse du site : à"
                f" remplacer dans copilot/{name}/manifest.json avant de diffuser le paquet"
            )


def main(argv):
    sync, do_package = "--sync" in argv, "--package" in argv
    errors = []
    check_shared(errors, sync)
    marketplace_file = ROOT / ".claude-plugin" / "marketplace.json"
    marketplace = json.loads(marketplace_file.read_text(encoding="utf-8"))
    if not marketplace.get("name") or not marketplace.get("owner", {}).get("name"):
        errors.append("marketplace.json : name ou owner.name manquant")
    plugin_dirs = [
        plugin_dir
        for entry in marketplace.get("plugins", [])
        if (plugin_dir := check_plugin(entry, ROOT, errors)) is not None
    ]
    check_unique_skills(plugin_dirs, errors)
    check_chatgpt(chatgpt_expected(marketplace, plugin_dirs), errors, sync)
    copilot = check_copilot(marketplace, plugin_dirs, errors)
    if errors:
        print("\n".join(f"ERREUR {error}" for error in errors))
        return 1
    print(f"OK : {len(plugin_dirs)} plugin(s) vérifié(s)")
    if do_package:
        package(plugin_dirs, copilot)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
