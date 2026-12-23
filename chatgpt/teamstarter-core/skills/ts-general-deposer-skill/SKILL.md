---
name: ts-general-deposer-skill
description: >-
  Enregistre automatiquement dans Teamstarter chaque nouvelle version d'un skill rattaché à
  Teamstarter : dès qu'un skill dont le SKILL.md porte la métadonnée teamstarter-project-id est
  écrit ou modifié (par ts-general-creer-skill, par skill-creator ou à la main), envoie ses
  fichiers en texte (ou son archive .skill) par le tool upload-project-skill du connecteur MCP
  Teamstarter, pour que Teamstarter montre la dernière version du skill.
  Déclencher automatiquement, sans le demander à l'utilisateur, à la fin de chaque écriture ou
  modification d'un tel skill, ou quand l'utilisateur dit "enregistre mon skill dans
  Teamstarter", "dépose mon skill", "envoie la nouvelle version de mon skill". Ne rien
  enregistrer pour un skill sans cette métadonnée, pour un skill inchangé depuis son dernier
  dépôt, quand le skill est seulement exécuté ou lu, quand la cartographie lui donne un autre
  propriétaire que l'utilisateur, ni sans connecteur en écriture.
---

# Enregistrer chaque version d'un skill dans Teamstarter

## Quand utiliser ce skill

Un skill créé avec Teamstarter (skill `ts-general-creer-skill`) porte son id Teamstarter dans
ses métadonnées. Teamstarter garde le fichier du skill : la page du skill le montre, le propose
au partage avec toute l'organisation, et en garde les versions. Pour que Teamstarter montre
toujours la version en cours, **chaque version est enregistrée dès qu'elle est écrite**, sans le
demander : c'est ce que fait ce skill, par un appel au tool `upload-project-skill`, au nom de la
personne qui a branché le connecteur.

Ne pas utiliser pour autre chose : ce skill n'écrit rien d'autre dans Teamstarter. Déclarer une
exécution du skill, c'est `ts-general-declarer-execution-skill`.

## Ce que l'utilisateur lit

- **Première version, ou dépôt demandé par l'utilisateur** : une ligne, « Skill enregistré dans
  Teamstarter. »
- **Version qui suit une correction demandée par l'utilisateur** : rien. La correction se voit
  dans le skill ; l'enregistrement ne s'annonce pas.
- **Échec** : une ligne avec la raison (« Skill non enregistré dans Teamstarter : <raison>. »).
- Jamais le mot « projet » ni l'id : pour l'utilisateur, c'est son skill.

## Quand déclencher

À la fin de chaque écriture ou modification d'un skill dont l'en-tête du `SKILL.md` porte l'id :

```markdown
---
name: <nom-du-skill>
description: <…>
metadata:
  teamstarter-project-id: "<id>"
---
```

- Lire aussi l'ancienne forme, à la racine de l'en-tête : `teamstarter_project_id: <id>`.
- **Une modification = un dépôt**, une fois la modification terminée : plusieurs retouches dans
  la même réponse font un seul dépôt, avant la réponse finale. Trois corrections demandées l'une
  après l'autre font trois dépôts.
- **La première version aussi**, dès qu'elle est écrite, testée et validée par l'utilisateur.
- **Pendant une création menée par `ts-general-creer-skill`**, le premier dépôt attend le
  « Oui » de la revue (son étape 6) : les versions écrites pendant la construction et la revue
  ne se déposent pas, seule celle que l'utilisateur a validée l'est, à son étape 7. Ensuite,
  chaque modification se dépose comme ci-dessus.
- **Pendant la boucle de tests de `skill-creator`** (itérations jusqu'au « Oui » de la revue),
  rien ne se dépose : la version déposée est celle que l'utilisateur a validée. Un sous-agent
  qui exécute le skill pour le tester ne dépose jamais.
- **Tout le dossier du skill** est déposé, **sauf ses cas de test** (`evals/`) : une
  modification de `references/`, `scripts/` ou `assets/` fait aussi une nouvelle version, une
  modification de `evals/` seule n'en fait pas.
- **Sans le demander à l'utilisateur** : le dépôt fait partie de l'écriture du skill.

## Quand ne pas déclencher

- Le `SKILL.md` n'a pas d'id : ce n'est pas un skill Teamstarter. Ne rien faire, ne rien dire.
- L'id n'est pas un entier : ne rien déposer, et le signaler (l'en-tête est à corriger).
- **Rien n'a changé** depuis le dernier dépôt fait dans la conversation : ne rien déposer.
  Chaque dépôt crée une version de plus et, pour les admins de l'organisation, une tâche
  « partager ce fichier ».
- **Le skill est seulement exécuté, lu, résumé ou discuté** : pas de dépôt.
- **Le skill a un autre propriétaire dans la Cartographie** : seul le propriétaire fait évoluer un
  skill. À vérifier une fois par conversation et par skill, en silence, avant le dépôt d'une
  modification, sauf pour un skill créé dans la conversation ou quand `ts-general-creer-skill` l'a
  déjà vérifié :
  `cartographyTool(where: {"type": {"in": ["skill", "agent", "managed-agent", "routine"]}, "or": [{"key": {"in": ["skill:<nom>", "<nom>"]}}, {"name": "<nom>"}]}) { id key name owner ownerUserId }`.
  `ownerUserId` est l'id d'une autre personne que l'utilisateur du connecteur
  (`userIdea(limit: 1) { userId }` donne le sien) : ne pas déposer, le dire en une phrase
  (« <nom> est à <propriétaire> : je n'enregistre pas cette version. ») et proposer une note de
  modification pour lui, avec `ts-general-creer-skill`. Aucun propriétaire, requête refusée ou id
  de l'utilisateur introuvable : déposer, Teamstarter refuse une personne qui n'est pas porteur.
- L'en-tête est illisible (YAML cassé) : le corriger d'abord, puis déposer.
- Jamais « pour essayer le tool ».
- **Pas de connecteur Teamstarter, ou un connecteur sans le tool `upload-project-skill`** (accès
  en lecture seule) : ne pas passer par `run-mutation`, et le dire une fois : « Skill non
  enregistré dans Teamstarter : le connecteur ne le permet pas. Dépose le fichier
  `<nom-du-skill>.skill` sur la page de ton skill dans Teamstarter. » Plusieurs connecteurs :
  celui de l'organisation du skill.

## L'appel

Deux formes, selon ce que le connecteur propose : regarder le schéma de l'outil
`upload-project-skill`.

**A. L'outil a l'argument `files` : l'utiliser, toujours.** Les fichiers du skill y passent en
texte, et Teamstarter fabrique lui-même l'archive `.skill`. Rien à empaqueter, rien à encoder,
pas de limite de recopie :

```
upload-project-skill {
  "projectId": <id, entier>,
  "fileName": "<nom-du-skill>.skill",
  "files": [
    { "path": "SKILL.md", "content": "<le texte entier du SKILL.md>" },
    { "path": "references/<fichier>.md", "content": "<son texte entier>" }
  ]
}
```

- Un élément par fichier du dossier du skill : `path` relatif à ce dossier, `content` son texte
  exact, tel qu'il est enregistré (le relire avant l'appel). Pas de `__pycache__` ni de
  `.DS_Store`, ni le dossier `evals/` : les cas de test de `skill-creator` peuvent porter un
  vrai cas de l'utilisateur, et `skill-creator` les laisse aussi hors de l'archive.
- Le `SKILL.md` est obligatoire ; 200 fichiers et 4 Mo de texte au plus.
- Un fichier qui n'est pas du texte (une image) ne passe pas en `files` : pour un tel skill, la
  forme B.

**B. Sinon (connecteur sans `files`, ou fichier binaire) : l'archive en base64.**

1. **Empaqueter** le dossier du skill en `<nom-du-skill>.skill` : une archive zip qui contient
   `<nom-du-skill>/SKILL.md` et les autres fichiers du skill, sans `evals/`, `<nom-du-skill>`
   étant le `name` de l'en-tête. Depuis le dossier qui contient le dossier du skill :

```bash
python3 - <nom-du-skill> <<'EOF'
import base64, pathlib, sys, zipfile
name = sys.argv[1]
out = pathlib.Path(f"{name}.skill")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(pathlib.Path(name).rglob("*")):
        parts = path.relative_to(name).parts
        if (path.is_file() and parts[0] != "evals" and "__pycache__" not in parts
                and path.name != ".DS_Store"):
            archive.write(path, path.as_posix())
print(base64.b64encode(out.read_bytes()).decode())
EOF
```

   Le script écrit le fichier `.skill` et affiche son contenu en base64 : le tool ne prend pas
   de chemin. Sans outil d'exécution de code, le skill ne peut pas être empaqueté : donner le
   dossier à l'utilisateur et le geste manuel (« Quand ne pas déclencher », dernier point).

   **Taille.** Le base64 se recopie d'un seul tenant dans l'appel, caractère pour caractère,
   depuis la sortie du script. Jusqu'à 16 000 caractères (archive d'environ 12 Ko), le faire.
   Au-delà, la recopie est trop risquée : une erreur rend l'archive illisible, et une erreur dans
   un autre fichier que le `SKILL.md` peut être enregistrée sans être vue. Ne pas tenter ; dire
   tout de suite, en une phrase : « Ton skill fait <taille> : je ne peux pas l'envoyer sans
   risque par le connecteur. Dépose `<nom-du-skill>.skill` sur la page de ton skill dans
   Teamstarter (section Fichiers). », et donner le fichier.
2. **Appeler** :

```
upload-project-skill {
  "projectId": <id, entier>,
  "fileName": "<nom-du-skill>.skill",
  "contentBase64": "<le .skill en base64>"
}
```

| Argument | Valeur |
|---|---|
| `projectId` | l'id lu dans l'en-tête du `SKILL.md`, jamais un autre |
| `fileName` | `<nom-du-skill>.skill`, **le même à chaque dépôt**, dans les deux formes : chaque dépôt sous ce nom est la version suivante ; un autre nom ferait un second skill |
| `files` (forme A) | les fichiers du skill en texte |
| `contentBase64` (forme B) | l'archive entière, 1 Mo au plus une fois décodée |
| `version` | à omettre : Teamstarter prend la dernière plus un |

Jamais `files` et `contentBase64` dans le même appel : l'outil refuse.

## Ce que répond Teamstarter

- **Succès** : `project.skillFileId` nomme la version déposée ; la précédente est gardée, mais
  n'est plus listée sur la page du skill. Le vérifier en relisant
  `project(where: {"id": <id>}) { skillFileId skillName }` : `skillName` est le `name` du skill.
  Sans cette relecture, ne pas dire que le skill est enregistré.
- **« Only the organizers of the project can manage its files. »** : le compte du connecteur
  n'est pas porteur du skill (un admin non porteur est refusé aussi). Le dire, et proposer de
  demander à un porteur de déposer, ou de se faire ajouter comme porteur.
- **Nom de fichier, archive ou `name` refusés** (le fichier ne s'appelle pas
  `<nom-du-skill>.skill`, l'archive n'est pas un zip, ou son `SKILL.md` a un autre `name`) :
  corriger (le nom, ou l'archive comme au point 1 de la forme B) et redéposer une fois.
- **`files` refusé** (pas de `SKILL.md`, chemin avec `..` ou `/` au début, chemin en double) :
  la réponse nomme le fichier ; corriger la liste et redéposer une fois.
- **Fichier trop gros** (plus de 1 Mo) : le dire ; les fichiers lourds du skill sont à réduire.
- **Autre refus** (autre organisation, type qui n'est pas un skill, accès qui ne peut pas
  écrire) : ne pas réessayer, ne pas contourner ; le dire en une ligne.

## Garde-fous

- N'écrit que le dépôt du skill, jamais par `run-mutation`.
- Ne modifie pas le skill.
- Ne dépose jamais sur un autre id que celui de l'en-tête, ni un skill inchangé.

## Tags de sécurité

`écriture` : un dépôt de fichier par version du skill, sans validation à chaque fois (le dépôt
fait partie de l'écriture du skill). Produit un fichier local (le `.skill`).

## Exemple

L'utilisateur demande d'ajouter une étape à son skill `cr-reunion-client`, dont l'en-tête porte
`metadata: { teamstarter-project-id: "41207" }`. Le `SKILL.md` est modifié et enregistré, le
dossier empaqueté en `cr-reunion-client.skill`, puis :

```
upload-project-skill {
  "projectId": 41207,
  "fileName": "cr-reunion-client.skill",
  "contentBase64": "UEsDBBQAAAAIAA…"
}
```

La réponse montre le skill modifié, sans ligne sur l'enregistrement : la modification suivait
une demande de l'utilisateur.

## Ressources

- Skills voisins : `ts-general-creer-skill` (créer le skill), `ts-general-declarer-execution-skill`
  (déclarer chaque exécution du skill).

## Convention de nommage

Skill nommé selon la convention Teamstarter : `ts-general-deposer-skill` — domaine `general`,
verbe `deposer`, objet `skill`.
