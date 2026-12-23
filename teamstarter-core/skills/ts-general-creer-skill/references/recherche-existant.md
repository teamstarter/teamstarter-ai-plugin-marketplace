# Chercher une idée ou un skill proche

Lu au point 3 du préambule de `ts-general-creer-skill`, et à la reprise d'un skill que
l'utilisateur nomme. Lecture seule, en silence : aucune de ces recherches ne s'annonce, et une
requête en erreur ne se dit pas.

## Mots-clés

Deux à quatre mots tirés de la tâche : l'**objet** (« compte rendu »), le **livrable**
(« synthèse »), l'**action** (« qualifier »), et le synonyme ou le mot anglais que les collègues
emploient (« mail » pour « e-mail »). Le nom d'un skill est souvent en anglais ou abrégé.

- Un radical, sans pluriel ni terminaison : `qualif`, `synth`. Trois lettres ramènent trop de
  mots (`tri` trouve « distribution ») : prendre l'objet à la place.
- Les accents comptent. Dans `iLike` et dans `$similarity`, remplacer une lettre accentuée par
  `_` (un caractère quelconque) : `r_union` trouve « réunion ». Dans `search` (cartographie),
  `_` se lit tel quel : prendre un morceau du mot sans accent (`union`).
- Une action très courante (« faire », « créer », « envoyer ») ne sert à rien seule.
- Une tâche de la Cartographie : ajouter son code (`SALES-T1.10`) pour la source 3.

## 1. L'outil IA

Comparer la tâche au nom et à la description des skills installés dans la conversation, sans
appel. Laisser de côté les skills qui servent à créer des skills ou à manier un format (`docx`,
`pdf`, `skill-creator`) et ceux des plugins Teamstarter : ils ne font pas la tâche. L'outil ne
montre ni le propriétaire d'un skill, ni les skills que les collègues n'ont pas partagés.

## 2. Teamstarter

```graphql
query($t: SequelizeJSON) { projectType(where: $t) { id tag isDisabled } }
```
variables : `{"t": {"tag": {"in": ["PROCESS_AUTOMATION_WITH_AI", "AI_SKILL"]}}}`

Puis, avec les ids trouvés, une ligne `idea` par mot-clé et une liste `project` pour tous :

```graphql
query($i1: SequelizeJSON, $i2: SequelizeJSON, $p: SequelizeJSON, $m: SequelizeJSON) {
  i1: idea(where: $i1, isLaunched: false, limit: 50) { ...I }
  i2: idea(where: $i2, isLaunched: false, limit: 50) { ...I }
  total: projectCount(where: $p)
  skills: project(where: $p, order: "reverse:updatedAt", limit: 50) { ...P }
  mine: project(where: $m, scopeForMe: true, order: "reverse:updatedAt", limit: 50) { ...P }
}
fragment I on idea {
  id createdAt isAnonymized titleWordings { value language } descriptionWordings { value language } author { fullname }
}
fragment P on project {
  id title shortDescription status skillName skillFileId d_organizerIds author { id fullname } organizers { id fullname }
}
```
variables (ici pour « réunion » et « compte rendu ») :
```json
{
  "i1": {"projectTypeId": {"in": [<ids>]}, "titleWordings": {"$similarity": ["r_union", 0.3]}},
  "i2": {"projectTypeId": {"in": [<ids>]}, "titleWordings": {"$similarity": ["compte rendu", 0.3]}},
  "p": {
    "projectTypeId": {"in": [<ids>]},
    "status": {"notIn": ["CANCELLED", "ENDED", "DELETED", "CAMPAIGN_FAILED", "TEMPLATE"]},
    "or": [
      {"title": {"iLike": "%r_union%"}}, {"shortDescription": {"iLike": "%r_union%"}}, {"skillName": {"iLike": "%r_union%"}},
      {"title": {"iLike": "%compte%rendu%"}}, {"shortDescription": {"iLike": "%compte%rendu%"}}, {"skillName": {"iLike": "%compte%rendu%"}}
    ]
  },
  "m": {"projectTypeId": {"in": [<ids>]}, "status": {"in": ["EMPTY", "DRAFT"]}}
}
```

- **Idées** : `$similarity` est le seul opérateur en `$` accepté ici. Il cherche dans le titre et
  la description, dans la langue de l'utilisateur. Un seul mot-clé (mot ou expression) par `idea` :
  avec deux `$similarity`, le dernier l'emporte.
- Une idée anonyme (`isAnonymized`, `author` vide) se propose sans nom d'auteur.
- **`total` au-dessus de 50** : lire les pages suivantes (`offset: 50`, `100`…), ou resserrer les
  mots-clés. Ne pas s'arrêter aux 50 premiers.
- **`mine`** ne filtre pas par mot-clé : il rend les brouillons de l'utilisateur, dont le titre a
  pu être reformulé. Garder son filtre `status` : `scopeForMe` ne restreint que `EMPTY` et
  `DRAFT`, et sans ce filtre la liste rend aussi les skills publiés ou en réalisation des
  collègues.
- **Un skill est à l'utilisateur** quand il est dans `mine` ou quand `d_organizerIds` contient
  son id (`regles-api.md`, « Qui est l'utilisateur du connecteur »). Id introuvable : comparer le
  nom des porteurs au nom de l'utilisateur, quand l'outil IA le connaît, sans le lui demander.
  Ni l'un ni l'autre : proposer « Reprendre ce skill » en plus des réponses de la ligne du
  collègue, plutôt que de lui proposer de demander à rejoindre son propre skill.
- **Le porteur à nommer** : l'auteur s'il est dans `organizers`, sinon le premier porteur. Un
  compte supprimé (« Ancien Collègue », dans la langue de l'utilisateur) ne se nomme pas : prendre un autre porteur ; s'il n'y en
  a pas, écarter ce skill.
- **À la reprise** d'un skill que l'utilisateur nomme : les listes `skills` et `mine` seulement,
  sans idées ni cartographie ; `skills` sans son filtre `status`, pour retrouver aussi un skill
  refusé ou terminé et le dire.
- **Les brouillons des collègues** (`EMPTY`, `DRAFT`) sont dans `skills`, même pour un membre qui
  n'est pas admin. **Ce que la recherche ne voit pas** : le skill d'un collègue
  en attente de validation (`UNDER_REVIEW`), que seuls les admins lisent.

## 3. La cartographie

Seulement si `list-schema` donne `cartographyTool`. Dans un appel à part : son échec ne doit pas
faire perdre la source 2.

```graphql
query($w: SequelizeJSON, $c1: String, $c2: String, $types: [String!]) {
  c1: cartographyTool(where: $w, search: $c1, types: $types, limit: 50) { ...C }
  c2: cartographyTool(where: $w, search: $c2, types: $types, limit: 50) { ...C }
}
fragment C on cartographyTool {
  id key name description location pluginName owner ownerUserId updatedAt taskTools { task { key name } }
}
```
variables : `{"w": {"retiredAt": null}, "c1": "union", "c2": "SALES-T1.10", "types": ["skill", "agent", "managed-agent", "routine"]}`

- `search` prend un seul mot ou une seule expression, et cherche dans le nom et la clé du skill,
  et dans le nom et le code des tâches qu'il fait. Une ligne par mot-clé.
- **Propriétaire** : celui de la cartographie, jamais les porteurs du skill dans Teamstarter.
  Son nom : `user(where: {"id": <ownerUserId>}) { fullname }`, sinon `owner`. Aucun des deux :
  « le skill *X* fait cette tâche », sans propriétaire.
- **Date** : ces données ne sont pas en temps réel. Un résultat qui ne vient que de là se dit
  « d'après la cartographie au <`updatedAt` du skill, en date courte> ».

## Rapprocher les trois sources

Le même skill dans plusieurs sources est un seul résultat : son nom installé, `skillName` dans
Teamstarter et `name` (ou `key` sans `skill:`) dans la cartographie. Teamstarter l'emporte pour
la question, parce qu'il dit où en est le skill.
