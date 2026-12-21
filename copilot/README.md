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
`https://app.teamstarter.co/mcp`, authentification OAuth (`OAuthPluginVault`).

Les plugins de cartographie ne sont pas portés : leur skill principal,
`ts-general-check-process-cartography`, dépasse les 64 000 caractères qu'accepte Copilot pour un
`SKILL.md`.

## Installer dans Microsoft 365 Copilot

1. Le paquet s'écrit dans `dist/copilot/teamstarter-core.zip` (étape 2).
2. Enregistrer l'OAuth du connecteur dans le portail des développeurs Teams (Tools → OAuth client
   registration) : client OAuth Teamstarter dont l'adresse de retour est
   `https://teams.microsoft.com/api/platform/v1.0/oAuthRedirect`, autorisation
   `https://app.teamstarter.co/oauth/authorize`, jeton et renouvellement
   `https://app.teamstarter.co/oauth/token`, scope `read-write`, PKCE activé (Teamstarter
   l'exige). Le client Teamstarter est public : si le portail exige un secret, une valeur
   quelconque convient, Teamstarter l'ignore.
   L'identifiant d'enregistrement donné par le portail contient l'ID du tenant : il ne s'écrit pas
   dans ce dépôt public. Construire le zip avec :
   `TEAMSTARTER_COPILOT_OAUTH_REFERENCE_ID=<identifiant> python3 scripts/check_plugins.py --package`.
   Sans cette variable, le zip garde un `referenceId` provisoire et le MCP ne se connecte pas.
3. Téléverser le zip dans le centre d'administration Microsoft 365 (Paramètres → Applications
   intégrées → Charger une application personnalisée), ou dans Teams pour un essai
   (Applications → Gérer vos applications → Charger une application), et le déployer aux
   utilisateurs concernés.

Chaque utilisateur se connecte ensuite une fois avec son compte Teamstarter quand Copilot appelle
le connecteur.

## Ne pas modifier ce dossier à la main

`manifest.json` et `skills/` sont écrits par `python3 scripts/check_plugins.py --sync` à partir du
plugin de la racine (`plugin.json`, `.mcp.json`, `skills/`) et des réglages `COPILOT_PLUGINS` du
script ; `python3 scripts/check_plugins.py` refuse une copie qui en diffère, et tout `SKILL.md`
de plus de 64 000 caractères. Seuls ce README et les icônes s'écrivent à la main.

Les pages de confidentialité et de conditions d'utilisation du manifeste (`COPILOT_DEVELOPER`)
pointent pour l'instant vers `https://teamstarter.co` : à remplacer par leurs adresses.
