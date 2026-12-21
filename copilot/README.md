# Plugins Teamstarter pour Microsoft 365 Copilot

Ce dossier contient les plugins du dépôt au format de Microsoft 365 Copilot (Copilot Cowork) : un
paquet d'app Microsoft 365 par plugin, au manifeste `devPreview`.

| Paquet | Contenu | Connecteur |
|---|---|---|
| `teamstarter-core.zip` | projets, skills, blocages, deslop, processus | oui |
| `teamstarter-cartography-standalone.zip` | cartographie RPT tenue en fichiers | non |
| `teamstarter-cartography-saas.zip` | cartographie dans la plateforme Teamstarter | oui |

Une organisation installe `teamstarter-core` et un seul des deux plugins de cartographie : ils
portent des skills de même nom.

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
`https://app.teamstarter.co/mcp`, authentification `OAuthPluginVault`. Son `referenceId` est
l'enregistrement OAuth fait dans le portail des développeurs Teams du tenant Teamstarter : le
même paquet sert tous les clients si cet enregistrement est réglé sur « Any Microsoft 365
organization » (Restrict usage by org).

`ts-general-check-process-cartography` dépasse les 64 000 caractères qu'accepte Copilot pour un
`SKILL.md`. Dans sa copie Copilot seulement, des sections entières (« The model », « Blockers »,
« Access to the OS and recurring agents », « Updating a map already sent » et, pour `saas`,
« Updating one task ») passent dans `references/` ; leur titre reste dans `SKILL.md` avec un
renvoi vers le fichier. Sa source est dans le dépôt teamstarter : le découpage se règle dans
`COPILOT_SPLITS` de `scripts/check_plugins.py`.

## Installer dans Microsoft 365 Copilot

1. Écrire les paquets : `python3 scripts/check_plugins.py --package` écrit
   `dist/copilot/<plugin>.zip`.
2. Téléverser le zip dans le centre d'administration Microsoft 365 (Paramètres → Applications
   intégrées → Charger une application personnalisée), ou dans Teams pour un essai
   (Applications → Gérer vos applications → Charger une application), et le déployer aux
   utilisateurs concernés.

## L'enregistrement OAuth (déjà fait, à refaire seulement s'il change)

Dans le portail des développeurs Teams (Tools → OAuth client registration), avec un client OAuth
créé par `https://app.teamstarter.co/oauth/register` pour l'adresse de retour
`https://teams.microsoft.com/api/platform/v1.0/oAuthRedirect` :

| Champ | Valeur |
|---|---|
| Authorization endpoint | `https://app.teamstarter.co/oauth/authorize` |
| Token et refresh endpoint | `https://app.teamstarter.co/oauth/token` |
| Scope | `read-write` |
| PKCE | activé (Teamstarter l'exige) |
| Client secret | une valeur quelconque si le portail l'exige : le client Teamstarter est public |
| Restrict usage by org | Any Microsoft 365 organization |
| Restrict usage by app | Any Teams app, ou laisser vide : `teamstarter-core` et `teamstarter-cartography-saas` partagent cet enregistrement |

L'identifiant d'enregistrement donné par le portail va dans `COPILOT_PLUGINS`
(`authorization.referenceId`) de `scripts/check_plugins.py`, puis `--sync` et `--package`.

## Ne pas modifier ce dossier à la main

`manifest.json` et `skills/` sont écrits par `python3 scripts/check_plugins.py --sync` à partir du
plugin de la racine (`plugin.json`, `.mcp.json`, `skills/`) et des réglages `COPILOT_PLUGINS` du
script ; `python3 scripts/check_plugins.py` refuse une copie qui en diffère, et tout `SKILL.md`
de plus de 64 000 caractères. Seuls ce README et les icônes s'écrivent à la main.

Les pages de confidentialité et de conditions d'utilisation du manifeste (`COPILOT_DEVELOPER`)
pointent pour l'instant vers `https://teamstarter.co` : à remplacer par leurs adresses.
