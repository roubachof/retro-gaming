# Commandes clavier — ES-DE et RetroArch

Mappings relevés sur l’installation macOS du projet le 2026-12-28. Les touches
RetroArch proviennent de `retroarch.cfg` et leurs tests macOS sont encore en
cours. ES-DE utilise maintenant un `es_input.xml` personnalisé : **Back = Tab**,
**X = X** et **Y = Y**, les autres mappings ES-DE reprenant les valeurs par défaut.

> **Important : l’application au premier plan change les raccourcis.** La
> configuration ES-DE validée est détaillée en section 3 ; les mappings
> RetroArch sont encore en cours de validation sur macOS.

## 1. Remplacer la manette pendant un jeu — RetroArch

| Action RetroArch | Touche clavier | Label dans les profils Microsoft Xbox v1 / SideWinder consultés |
| --- | --- | --- |
| Croix directionnelle | Flèches directionnelles | D-Pad |
| **B** | **Z** | **A** |
| **A** | **X** | **B** |
| **Y** | **A** | **X** |
| **X** | **S** | **Y** |
| Select | Maj droite | Back / `.` |
| Start | Entrée | Start / `..` |
| L | Q | White / L |
| R | W | Black / R |

**Attention à l’inversion des boutons Microsoft :** dans les profils consultés,
le bouton physique **A** correspond à **B** dans RetroArch, et le bouton physique
**B** correspond à **A** dans RetroArch. Le modèle exact de la manette n’ayant
pas été confirmé, cette colonne Microsoft est indicative ; les colonnes « Action
RetroArch » et « Touche clavier » décrivent la configuration réellement relevée.

### Commandes sans équivalent clavier configuré

| Commande | État dans `retroarch.cfg` |
| --- | --- |
| L2 / R2 — gâchettes | `nul` — aucune touche attribuée |
| L3 / R3 — clics des sticks | `nul` — aucune touche attribuée |
| Sticks analogiques | Axes non attribués au clavier |

Les flèches remplacent la **croix directionnelle numérique**, pas un stick
analogique. Un jeu qui exige une direction analogique précise, une gâchette ou
un clic de stick peut donc ne pas être entièrement jouable au clavier avec la
configuration actuelle.

## 2. Raccourcis utiles dans RetroArch

| Action | Touche |
| --- | --- |
| Ouvrir / fermer le menu RetroArch | `F1` |
| Quitter RetroArch et revenir à ES-DE | `Échap` |
| Pause / reprise | `P` |
| Sauvegarder un état RetroArch | `F2` |
| Charger un état RetroArch | `F4` |
| Slot d’état précédent / suivant | `F6` / `F7` |
| Capturer l’écran | `F8` |
| Réinitialiser le jeu | `H` |
| Accélération tant que la touche est maintenue | `L` |
| Ralenti tant que la touche est maintenue | `E` |
| Afficher / masquer les FPS | `F3` |

Les états `F2`/`F4` sont des **sauvegardes RetroArch**, pas nécessairement les
sauvegardes propres au jeu. Ces raccourcis supposent que **RetroArch** a le
focus clavier.

## 3. Remplacer la manette dans les menus — ES-DE

| Action ES-DE | Touche configurée | Usage |
| --- | --- | --- |
| Croix directionnelle | Flèches directionnelles | Naviguer dans les listes et grilles |
| **A** | **Entrée** | Confirmer, ouvrir ou lancer |
| **B** | **Retour arrière** | Retour / annuler |
| Start | `Échap` | Action Start, généralement le menu principal |
| Back | **`Tab`** | Action Back selon l’écran |
| Left / Right Shoulder | `Page préc.` / `Page suiv.` | Changer de liste ou de système selon le contexte |
| Left / Right Trigger | `Début` / `Fin` | Actions Trigger selon l’écran |
| X | **`X`** | Action X selon l’écran |
| Y | **`Y`** | Action Y selon l’écran |
| Clic stick gauche / droit | `F2` / `F3` | Actions selon l’écran |
| Quitter ES-DE | `Cmd + Q` | Fermer l’application |

Sur un clavier Apple ou un MacBook :

- la touche étiquetée `delete` correspond généralement à **Retour arrière** ;
- **Page préc. / Page suiv.** se font avec `Fn + Flèche haut / bas` ;
- **Début / Fin** se font avec `Fn + Flèche gauche / droite` ;
- **Tab**, **X** et **Y** s’utilisent directement, sans `Fn`.

La configuration personnalisée a été rechargée sans erreur et validée le
2026-12-28 : navigation conservée, **Tab = Back**, **X = X** et **Y = Y**.

## 4. Atari ST et Amiga : clavier virtuel ≠ clavier Mac

Les tables précédentes mappent des **boutons RetroPad**. Elles ne définissent
pas une traduction directe d’un clavier Mac AZERTY vers le clavier de la machine
émulée.

### Atari ST — hatariB

Configuration relevée :

- `hatarib_host_keyboard = "1"` : le clavier physique est autorisé ;
- `hatarib_osk_layout = "0"` : le clavier affiché à l’écran est en **US QWERTY** ;
- `input_game_focus_toggle = "scroll_lock"` : le mode Game Focus est attribué à
  `Scroll Lock`, une touche souvent absente des claviers Mac.

La documentation hatariB indique que le clavier physique est mappé vers le
clavier Atari ST, mais que **RetroArch ignore la disposition du clavier de
l’OS et rapporte les touches comme un clavier US**. hatariB n’a pas d’option
directe pour choisir la disposition du clavier physique. Le réglage
**On-Screen Keyboard Layout** ne change que le clavier affiché à l’écran.

Pour un clavier virtuel français, choisir **French AZERTY** dans les options du
core, rubrique **Input**. Cela ne corrige pas automatiquement les touches du
clavier physique. Si elles restent décalées, il faut utiliser le clavier virtuel
ou remapper les touches concernées dans RetroArch.

Avec le mapping clavier actuel, les commandes du clavier virtuel hatariB sont :

| Action hatariB | RetroPad | Touche Mac actuelle |
| --- | --- | --- |
| Ouvrir le clavier virtuel | L1 | `Q` |
| Choisir une touche | D-Pad | Flèches |
| Appuyer / confirmer | L1 | `Q` |
| Fermer / annuler | R1 | `W` |
| Ouvrir en mode one-shot | R1 | `W` |
| Valider et refermer en one-shot | L1 | `Q` |
| Changer la position du clavier | X | `S` |

Les modificateurs Shift, Control et Alt sont des touches persistantes dans ce
clavier virtuel. Le mode **Game Focus** capture le clavier et la souris pour
éviter que RetroArch intercepte les touches ; si `Scroll Lock` est indisponible,
il faut lui attribuer une autre touche libre dans les réglages Input/Hotkeys de
RetroArch.

### Amiga — PUAE

PUAE ouvre son clavier virtuel avec **RetroPad Select**
(`puae_mapper_select = "TOGGLE_VKBD"`). Comme
`input_player1_select = "rshift"` et `keyboard_gamepad_enable = "true"`, la
séquence à essayer est :

1. **Maj droite** pour ouvrir le clavier virtuel ;
2. **Flèches** pour choisir une touche ;
3. **Z** pour appuyer sur la touche sélectionnée ;
4. **Maj droite** pour le refermer.

| Action dans le clavier virtuel PUAE | RetroPad | Touche Mac à essayer |
| --- | --- | --- |
| Ouvrir / fermer | Select | `Maj droite` |
| Déplacer | D-Pad | Flèches |
| Appuyer sur la touche | B | `Z` |
| Changer la transparence | A | `X` |
| Caps Lock | Y | `A` |
| Espace | X | `S` |
| Retour | Start | `Entrée` |

La documentation PUAE prévoit aussi les curseurs, `Entrée` et `Caps Lock` du
clavier physique dans ce clavier virtuel. `Right Control` bascule entre
joystick et souris (`puae_mapper_mouse_toggle = "RETROK_RCTRL"`).

La valeur `puae_physical_keyboard_pass_through = "disabled"` est relevée dans
la configuration, mais le core qualifie cette option d’**option legacy sans effet
avec RetroArch actuel**. Il ne faut donc pas la présenter comme une solution
fiable pour le clavier Mac. Pour saisir une touche précise, le clavier virtuel
est la piste la plus prévisible.

> Les séquences hatariB et PUAE ci-dessus sont déduites des réglages locaux et
> des documentations des cores ; elles ne sont pas encore validées visuellement
> sur cette machine. Pour établir une correspondance AZERTY exacte, relever le
> jeu, la touche machine attendue, la touche Mac pressée et le résultat obtenu.

## 5. Neo Geo AES/MVS — FBNeo

FBNeo associe **Coin 1** au bouton libretro **Select** et **Start 1** au bouton
**Start**. Avec le mapping clavier actuel (`input_player1_select = "rshift"` et
`input_player1_start = "enter"`), validé par test utilisateur dans Windjammers
le 2026-12-28 :

| Action Neo Geo | Bouton libretro | Touche Mac actuelle | État |
| --- | --- | --- | --- |
| Insérer une pièce (Coin 1) | Select | **Maj droite** | Validé dans Windjammers le 2026-12-28 |
| Démarrer la partie (Start 1) | Start | **Entrée** | Validé dans Windjammers le 2026-12-28 |

Ne pas changer `input_player1_select` globalement pour un besoin Neo Geo : cette
touche sert aussi au clavier virtuel PUAE. Utiliser un override propre à
FBNeo/Neo Geo si un besoin spécifique apparaît.

## 6. Si une commande ne répond pas

1. Vérifier quelle application a le focus : **ES-DE** ou **RetroArch**. Les
   mêmes touches n’y ont pas les mêmes fonctions.
2. Vérifier que le jeu utilise bien les boutons libretro mappés ci-dessus. Sur
   **Atari ST** et **Amiga**, certains jeux attendent plutôt un clavier ou une
   souris émulés : la table de manette ne suffit alors pas.
3. Si les mappings sont modifiés dans les réglages d’input d’ES-DE ou de
   RetroArch, mettre à jour ce document pour conserver la correspondance réelle.

## Références

- Configuration RetroArch : `retroarch.cfg`, entrées `input_player1_*` et
  `input_*` pour les raccourcis.
- ES-DE : configuration personnalisée `es_input.xml` (16 mappings), rechargement
  confirmé par le journal « Added keyboard with custom configuration » ;
- Mappings par défaut ES-DE : fonction `loadDefaultKBConfig()` dans
  [InputManager.cpp](https://gitlab.com/es-de/emulationstation-de/-/blob/master/es-core/src/InputManager.cpp).
- Profils Microsoft consultés : `Microsoft_X-Box_pad_v1_US.cfg` et profil HID
  `Microsoft(R)Sidewinder(R)_Game_Pad_USB.cfg`.
- Atari ST : [documentation hatariB](https://docs.libretro.com/library/hatarib/)
  et [README du core](https://github.com/bbbradsmith/hatariB), sections Keyboard,
  On-Screen Keyboard et Quirks.
- Amiga : [documentation PUAE](https://docs.libretro.com/library/puae/),
  section Virtual keyboard, et options locales `PUAE.opt`.
