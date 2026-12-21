#!/usr/bin/env python3
"""
Vérifie et empaquette les plugins du marketplace Teamstarter.

Usage, depuis la racine du dépôt :
    python3 scripts/check_plugins.py              # vérifie tout, code retour 1 si erreur
    python3 scripts/check_plugins.py --sync       # recopie fichiers partagés, chatgpt/ et copilot/
    python3 scripts/check_plugins.py --package    # vérifie, puis écrit les zips dans dist/

Vérifie :
  - .claude-plugin/marketplace.json : name, owner.name, plugins[].name et source, description de
    500 caractères au plus ;
  - chaque plugin : .claude-plugin/plugin.json (name = nom du marketplace, sans mcpServers,
    description de 500 caractères au plus : l'import claude.ai refuse le zip au-delà),
    .mcp.json (serveur http avec url), ni dossier bin/ (refusé par claude.ai) ni hooks/ (pas de
    hook pour l'instant) ;
  - chaque skill : frontmatter limité aux clés du format agentskills.io, name = dossier, format
    ts-domaine-verbe-objet, 64 caractères au plus, description de 1024 caractères au plus et sans
    chevron, fichiers references/ et scripts/ cités qui existent ;
  - les copies des fichiers partagés (SHARED) identiques à leur source ;
  - chatgpt/ identique au marketplace, sans les fichiers MCP (voir CHATGPT_DIR) ;
  - copilot/ : le paquet Microsoft 365 Copilot de chaque plugin de COPILOT_PLUGINS (manifest.json
    écrit à partir de plugin.json et .mcp.json, skills copiés, icônes présentes aux bonnes
    tailles), chaque SKILL.md de 64 000 caractères au plus (voir COPILOT_DIR) ;
  - un nom de skill dans un seul plugin, sauf les variantes des deux plugins de cartographie
    (VARIANT_PLUGINS), qui ne s'installent pas ensemble.

--package écrit dans dist/ :
  - <plugin>.zip : le plugin, à téléverser dans claude.ai (Personnaliser > Plugins > Ajouter) ;
  - chatgpt/<plugin>.zip : le plugin sans .mcp.json, à téléverser dans un workspace ChatGPT ;
  - copilot/<plugin>.zip : manifest.json, color.png, outline.png et skills/ à la racine, à
    téléverser dans le centre d'administration Microsoft 365 (Copilot) ;
  - skills/<plugin>/<skill>.zip : chaque skill seul, dossier du skill à la racine du zip, à
    téléverser comme skill dans claude.ai ou ChatGPT ; rangé par plugin, parce que les deux
    plugins de cartographie ont des skills de même nom.

Stdlib uniquement.
"""

import json
import re
import struct
import uuid
import shutil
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

# Microsoft 365 Copilot (Copilot Cowork) lit un plugin sous forme de paquet d'app Microsoft 365 :
# manifest.json (manifeste « devPreview ») avec agentSkills (un dossier par skill) et
# agentConnectors (le serveur MCP distant), color.png (192 x 192) et outline.png (32 x 32, blanc
# sur fond transparent), skills/<nom>/SKILL.md. Copilot refuse un SKILL.md de plus de 64 000
# caractères : un skill plus long voit des sections entières passer dans references/ dans la copie
# Copilot seulement (COPILOT_SPLITS), son titre restant dans SKILL.md avec un renvoi, pour que les
# renvois d'une section à l'autre (« see "The model" ») mènent toujours quelque part. Les deux
# plugins de cartographie deviennent deux plugins Copilot, qui ne s'installent pas ensemble.
# --sync écrit copilot/<plugin>/manifest.json et skills/ ; les icônes et copilot/README.md
# s'écrivent à la main.
COPILOT_DIR = ROOT / "copilot"
COPILOT_SKILL_MAX = 64000
COPILOT_MAX_SKILLS = 20
COPILOT_HANDWRITTEN = {"README.md", "color.png", "outline.png"}
COPILOT_ICONS = {"color.png": (192, 192), "outline.png": (32, 32)}
COPILOT_SCHEMA = (
    "https://developer.microsoft.com/json-schemas/teams/vDevPreview/MicrosoftTeams.schema.json"
)
# Pages légales du développeur, exigées par le manifeste : à remplacer par les pages de
# confidentialité et de conditions d'utilisation de Teamstarter quand elles ont une adresse fixe.
COPILOT_DEVELOPER = {
    "name": "Teamstarter",
    "websiteUrl": "https://teamstarter.co",
    "privacyUrl": "https://teamstarter.co",
    "termsOfUseUrl": "https://teamstarter.co",
}
COPILOT_PLUGINS = {
    "teamstarter-core": {
        "name": {
            "short": "Teamstarter",
            "full": "Teamstarter : projets, skills et blocages",
        },
        "short_description": "Créer et suivre ses projets Teamstarter, créer un skill, déclarer un blocage.",
        "accentColor": "#7D84FE",
        "connectors": {
            "teamstarter": {
                "displayName": "Teamstarter",
                "description": (
                    "Le connecteur MCP Teamstarter : projets, skills, blocages et idées"
                    " d'automatisation de l'organisation, avec le compte Teamstarter de"
                    " l'utilisateur."
                ),
                # Enregistrement OAuth du portail des développeurs Teams (Tools > OAuth client
                # registration) fait dans le tenant Teamstarter, avec le client OAuth Teamstarter
                # dont l'adresse de retour est
                # https://teams.microsoft.com/api/platform/v1.0/oAuthRedirect. Pour servir tous
                # les clients : « Restrict usage by org » réglé sur « Any Microsoft 365
                # organization ».
                "authorization": {
                    "type": "OAuthPluginVault",
                    "referenceId": (
                        "MWFmMGM3ZGItYzczMy00Nzc4LTg5ZDAtMDIwNjkxZTJhYzgzIyMzMjk0MDg1NS1kOGM0LTRlMTct"
                        "OGU5MS02ZjA4MTlkZjg3NTA="
                    ),
                },
            }
        },
    },
    "teamstarter-cartography-standalone": {
        "name": {
            "short": "Teamstarter Carto (fichiers)",
            "full": "Teamstarter : cartographie des rôles, processus et tâches, en fichiers",
        },
        "short_description": "Cartographier son travail et ses données, référentiel RPT tenu en fichiers.",
        "accentColor": "#7D84FE",
        "connectors": {},
    },
    "teamstarter-cartography-saas": {
        "name": {
            "short": "Teamstarter Carto",
            "full": "Teamstarter : cartographie des rôles, processus et tâches, dans la plateforme",
        },
        "short_description": "Cartographier son travail et ses données dans la Cartographie Teamstarter.",
        "accentColor": "#7D84FE",
        "connectors": {},
    },
}
# Le connecteur de teamstarter-cartography-saas est celui de teamstarter-core, même enregistrement.
COPILOT_PLUGINS["teamstarter-cartography-saas"]["connectors"] = COPILOT_PLUGINS[
    "teamstarter-core"
]["connectors"]

# Sections déplacées dans references/ dans la copie Copilot : (plugin, skill) -> [(titre exact de
# la section dans SKILL.md, fichier de references/)]. Le skill source est dans le dépôt teamstarter.
_CARTO_SPLITS = [
    ("## The model", "model.md"),
    ("## Blockers", "blockers.md"),
    ("## Access to the OS and recurring agents", "os-access-and-agents.md"),
    ("## Updating a map already sent", "updating-a-map.md"),
]
COPILOT_SPLITS = {
    ("teamstarter-cartography-standalone", "ts-general-check-process-cartography"): _CARTO_SPLITS,
    ("teamstarter-cartography-saas", "ts-general-check-process-cartography"): _CARTO_SPLITS
    + [("## Updating one task", "updating-one-task.md")],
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
# L'import d'un plugin dans claude.ai (Paramètres de l'organisation > Plugins) refuse un plugin.json
# dont la description dépasse 500 caractères : « Plugin description must be at most 500
# characters » (teamstarter-core 0.11.3, 880 caractères, refusé le 2026-12-16).
PLUGIN_DESCRIPTION_MAX = 500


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
    for where, description in (
        ("plugin.json", plugin.get("description", "")),
        ("marketplace.json", entry.get("description", "")),
    ):
        if len(description) > PLUGIN_DESCRIPTION_MAX:
            errors.append(
                f"{source} : description de {len(description)} caractères dans {where}"
                f" ({PLUGIN_DESCRIPTION_MAX} max, refusée à l'import claude.ai)"
            )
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


def split_sections(text, moves, where, errors):
    """Retire de text les sections de moves ; renvoie (texte, {fichier: contenu})."""
    lines = text.split("\n")
    headings, fence = [], False
    for index, line in enumerate(lines):
        if line.startswith("```"):
            fence = not fence
        elif not fence and re.match(r"^#{1,2} ", line):
            headings.append(index)
    headings.append(len(lines))
    moved = {}
    for title, filename in moves:
        starts = [i for i in headings[:-1] if lines[i] == title]
        if len(starts) != 1:
            errors.append(f"{where} : section « {title} » introuvable ou en double")
            continue
        start = starts[0]
        end = next(i for i in headings if i > start)
        body = "\n".join(lines[start + 1 : end]).strip("\n")
        moved[f"references/{filename}"] = f"# {title[3:]}\n\n{body}\n"
        pointer = (
            f"Read `references/{filename}` and follow it: this whole section is there. It was"
            " moved out of this file so that it stays within the 64,000 characters Copilot"
            " accepts for a SKILL.md."
        )
        lines[start + 1 : end] = ["", pointer, ""]
        shift = 3 - (end - start - 1)
        headings = [i if i <= start else i + shift for i in headings]
    return "\n".join(lines), moved


def copilot_skill_files(plugin_dir, skill_dir, errors):
    """Fichiers d'un skill dans la copie Copilot : chemin relatif au skill -> Path ou octets."""
    files = {
        path.relative_to(skill_dir).as_posix(): path
        for path in sorted(skill_dir.rglob("*"))
        if path.is_file() and not EXCLUDED_FROM_ZIP & set(path.parts)
    }
    moves = COPILOT_SPLITS.get((plugin_dir.name, skill_dir.name))
    if moves:
        where = skill_dir.relative_to(ROOT)
        text, moved = split_sections(files["SKILL.md"].read_text("utf-8"), moves, where, errors)
        files["SKILL.md"] = text.encode()
        for relative, content in moved.items():
            if relative in files:
                errors.append(f"{where} : {relative} existe déjà, choisir un autre nom")
            files[relative] = content.encode()
    return files


def copilot_manifest(plugin_dir):
    """manifest.json du paquet Microsoft 365 Copilot d'un plugin de COPILOT_PLUGINS."""
    plugin = json.loads((plugin_dir / ".claude-plugin" / "plugin.json").read_text("utf-8"))
    config = COPILOT_PLUGINS[plugin_dir.name]
    skills = sorted(p.name for p in (plugin_dir / "skills").iterdir() if p.is_dir())
    servers = {}
    if (plugin_dir / ".mcp.json").is_file():
        servers = json.loads((plugin_dir / ".mcp.json").read_text("utf-8")).get("mcpServers", {})
    connectors = []
    for server_name, server in sorted(servers.items()):
        connector = config["connectors"][server_name]
        connectors.append(
            {
                "id": server_name,
                "displayName": connector["displayName"],
                "description": connector["description"],
                "toolSource": {
                    "remoteMcpServer": {
                        "mcpServerUrl": server["url"],
                        "authorization": connector["authorization"],
                    }
                },
            }
        )
    manifest = {
        "$schema": COPILOT_SCHEMA,
        "manifestVersion": "devPreview",
        "version": plugin["version"],
        # Le même identifiant que celui que donne « atk import agentplugin » à ce plugin : un
        # nouveau paquet remplace l'app déjà déployée au lieu d'en ajouter une seconde.
        "id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"openplugin:{plugin['name']}")),
        "developer": COPILOT_DEVELOPER,
        "name": config["name"],
        "description": {"short": config["short_description"], "full": plugin["description"]},
        "icons": {"color": "color.png", "outline": "outline.png"},
        "accentColor": config["accentColor"],
        "agentSkills": [{"folder": f"./skills/{skill}"} for skill in skills],
    }
    if connectors:
        manifest["agentConnectors"] = connectors
    return manifest


def png_size(path):
    data = path.read_bytes()[:24]
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


def check_copilot_plugin(plugin_dir, errors):
    """Limites du paquet Copilot : longueurs du manifeste, nombre et taille des skills."""
    manifest = copilot_manifest(plugin_dir)
    where = f"copilot/{plugin_dir.name}"
    for field, limit in (("short", 30), ("full", 100)):
        if len(manifest["name"][field]) > limit:
            errors.append(f"{where} : name.{field} de plus de {limit} caractères")
    for field, limit in (("short", 80), ("full", 4000)):
        if len(manifest["description"][field]) > limit:
            errors.append(f"{where} : description.{field} de plus de {limit} caractères")
    if len(manifest["agentSkills"]) > COPILOT_MAX_SKILLS:
        errors.append(f"{where} : plus de {COPILOT_MAX_SKILLS} skills")
    for skill_dir in sorted(p for p in (plugin_dir / "skills").iterdir() if p.is_dir()):
        skill_md = copilot_skill_files(plugin_dir, skill_dir, errors)["SKILL.md"]
        content = skill_md.read_bytes() if isinstance(skill_md, Path) else skill_md
        size = len(content.decode("utf-8"))
        if size > COPILOT_SKILL_MAX:
            errors.append(
                f"{where}/skills/{skill_dir.name} : SKILL.md de {size} caractères"
                f" ({COPILOT_SKILL_MAX} max dans Copilot) : déplacer du détail dans references/"
                " (à la source, ou par COPILOT_SPLITS)"
            )
    for icon, expected in COPILOT_ICONS.items():
        path = COPILOT_DIR / plugin_dir.name / icon
        if not path.is_file():
            errors.append(f"{where} : {icon} manquant")
        elif png_size(path) != expected:
            errors.append(f"{where} : {icon} pas en PNG {expected[0]} x {expected[1]}")


def copilot_expected(plugin_dirs):
    """Contenu attendu de copilot/ (hors fichiers écrits à la main)."""
    expected = {}
    for plugin_dir in plugin_dirs:
        if plugin_dir.name not in COPILOT_PLUGINS:
            continue
        manifest = json.dumps(copilot_manifest(plugin_dir), ensure_ascii=False, indent=2) + "\n"
        expected[f"{plugin_dir.name}/manifest.json"] = manifest.encode()
        for skill_dir in sorted(p for p in (plugin_dir / "skills").iterdir() if p.is_dir()):
            for relative, source in copilot_skill_files(plugin_dir, skill_dir, []).items():
                expected[f"{plugin_dir.name}/skills/{skill_dir.name}/{relative}"] = source
    return expected


def check_copilot(expected, errors, sync):
    actual = {}
    if COPILOT_DIR.is_dir():
        for path in COPILOT_DIR.rglob("*"):
            if path.is_file() and not EXCLUDED_FROM_ZIP & set(path.parts):
                if path.name not in COPILOT_HANDWRITTEN:
                    actual[path.relative_to(COPILOT_DIR).as_posix()] = path
    stale = sorted(set(actual) - set(expected))
    for relative, source in expected.items():
        content = source.read_bytes() if isinstance(source, Path) else source
        if relative not in actual or actual[relative].read_bytes() != content:
            stale.append(relative)
    if not sync:
        if stale:
            errors.append(
                f"copilot/ : {len(stale)} fichier(s) différent(s) du marketplace, dont"
                f" copilot/{sorted(stale)[0]} : lancer avec --sync"
            )
        return
    for relative in stale:
        target, source = COPILOT_DIR / relative, expected.get(relative)
        if source is None:
            target.unlink()
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(source, Path):
            shutil.copy(source, target)
        else:
            target.write_bytes(source)
    for directory in sorted(COPILOT_DIR.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if directory.is_dir() and not any(directory.iterdir()):
            directory.rmdir()


def zip_dir(directory, target, prefix):
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(directory.rglob("*")):
            if path.is_file() and not EXCLUDED_FROM_ZIP & set(path.parts):
                archive.write(path, Path(prefix) / path.relative_to(directory))


def package(plugin_dirs):
    dist = ROOT / "dist"
    shutil.rmtree(dist, ignore_errors=True)
    (dist / "chatgpt").mkdir(parents=True)
    (dist / "copilot").mkdir(parents=True)
    for plugin_dir in plugin_dirs:
        zip_dir(plugin_dir, dist / f"{plugin_dir.name}.zip", "")
        chatgpt_dir = CHATGPT_DIR / plugin_dir.relative_to(ROOT)
        zip_dir(chatgpt_dir, dist / "chatgpt" / f"{plugin_dir.name}.zip", "")
        if plugin_dir.name in COPILOT_PLUGINS:
            copilot_dir = COPILOT_DIR / plugin_dir.name
            zip_dir(copilot_dir, dist / "copilot" / f"{plugin_dir.name}.zip", "")
        skills_dist = dist / "skills" / plugin_dir.name
        skills_dist.mkdir(parents=True)
        for skill_dir in sorted(p for p in (plugin_dir / "skills").iterdir() if p.is_dir()):
            zip_dir(skill_dir, skills_dist / f"{skill_dir.name}.zip", skill_dir.name)
    for built in sorted(dist.rglob("*.zip")):
        print(f"écrit : {built.relative_to(ROOT)}")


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
    for plugin_dir in plugin_dirs:
        if plugin_dir.name in COPILOT_PLUGINS:
            check_copilot_plugin(plugin_dir, errors)
    check_copilot(copilot_expected(plugin_dirs), errors, sync)
    if errors:
        print("\n".join(f"ERREUR {error}" for error in errors))
        return 1
    print(f"OK : {len(plugin_dirs)} plugin(s) vérifié(s)")
    if do_package:
        package(plugin_dirs)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
