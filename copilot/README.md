# Plugin Teamstarter pour Microsoft 365 Copilot

Ce dossier contient le plugin `teamstarter-core` au format de Microsoft 365 Copilot (Copilot
Cowork) : un paquet d'app Microsoft 365, au manifeste `devPreview`.

```
teamstarter-core.zip
├── manifest.json     ← agentSkills (un dossier par skill) et agentConnectors (le MCP Teamstarter)
├── color.png         ← 192 x 192
├── outline.png       ← 32 x 32, blanc sur fond transparent
└── skills/
    └── <skill>/
        ├── SKILL.md       ← 64 000 caractères au plus
        ├── references/    ← documents complémentaires
        ├── scripts/
        └── assets/
```

Le connecteur est déclaré dans `agentConnectors` : serveur MCP distant
`https://app.teamstarter.co/mcp`, sans bloc `authorization`. Le paquet ne dépend ainsi d'aucun
enregistrement OAuth propre à un tenant et se distribue tel quel à tous les clients.

Les plugins de cartographie ne sont pas portés : leur skill principal,
`ts-general-check-process-cartography`, dépasse les 64 000 caractères qu'accepte Copilot pour un
`SKILL.md`.

## Installer dans Microsoft 365 Copilot

1. Écrire le paquet : `python3 scripts/check_plugins.py --package` écrit
   `dist/copilot/teamstarter-core.zip`.
2. Téléverser le zip dans le centre d'administration Microsoft 365 (Paramètres → Applications
   intégrées → Charger une application personnalisée), ou dans Teams pour un essai
   (Applications → Gérer vos applications → Charger une application), et le déployer aux
   utilisateurs concernés.

Le serveur MCP Teamstarter demande une connexion OAuth (PKCE obligatoire). Sans bloc
`authorization`, c'est à Copilot de la mener à partir des métadonnées OAuth que publie le serveur :
à vérifier dans un tenant de test avant de distribuer le paquet.

## Ne pas modifier ce dossier à la main

`manifest.json` et `skills/` sont écrits par `python3 scripts/check_plugins.py --sync` à partir du
plugin de la racine (`plugin.json`, `.mcp.json`, `skills/`) et des réglages `COPILOT_PLUGINS` du
script ; `python3 scripts/check_plugins.py` refuse une copie qui en diffère, et tout `SKILL.md`
de plus de 64 000 caractères. Seuls ce README et les icônes s'écrivent à la main.

Les pages de confidentialité et de conditions d'utilisation du manifeste (`COPILOT_DEVELOPER`)
pointent pour l'instant vers `https://teamstarter.co` : à remplacer par leurs adresses.
