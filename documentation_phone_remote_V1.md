# Controleur Android 2.2 (ThinkPad Remote)

Serveur web léger en Python / Flask permettant de piloter un poste Linux (ThinkPad) depuis un téléphone ou un ancien appareil mobile (iPod / navigateur embarqué) sur le réseau local, avec transposition clavier AZERTY vers `ydotool` et suivi système via `/stats`.

## Fonctionnalités

* **Accueil (`/cmd`)** : contrôle du volume (`Vol -`, `Muet`, `Vol +`), lecture média (`Precedent`, `Play / Pause`, `Suivant`) via `pactl` et `playerctl`, et verrouillage de session (`Lock`) via `loginctl`.
* **Souris (`/mouse`, `/cmd`)** : pavé tactile (`Glisser = bouger | Tap = clic gauche`) ainsi que les boutons **Clic Gauche** et **Clic Droit** via `ydotool`.
* **Clavier AZERTY (`/type`, `/key`)** : saisie texte avec conversion `AZERTY_TO_QWERTY` (incluant `?`, `!`, `:`, `;`, `/`, `.`, accents, etc.) et touches dédiées **Espace**, **Retour** et **Entree**.
* **Monitoring (`/stats`)** : affichage de l'hôte, CPU, RAM, disque (`/`), charge, uptime, batterie et températures (rafraîchissement automatique toutes les 3 secondes lorsqu'on est sur la vue **Monitoring**, plus un bouton **Rafraichir**).

## Prérequis système (Linux)

* Python 3 avec `flask` installé dans l'environnement d'exécution.
* `ydotool` et `ydotoold` configurés avec un socket accessible (par exemple `/run/user/1000/.ydotool_socket`).
* `pactl`, `playerctl` et `loginctl` selon les actions utilisées depuis l'accueil.

## Pas à pas (issu de la conversation)

1. **Vérifier le démon `ydotoold` et le socket** :
   Dans un terminal sur le ThinkPad, vérifiez que `ydotoold` est actif et que le socket `/run/user/$(id -u)/.ydotool_socket` existe et appartient bien à votre utilisateur :
   ```bash
   pgrep -a ydotoold; ls -la /run/user/$(id -u)/.ydotool_socket /tmp/.ydotool_socket 2>/dev/null
   ```
   Si le socket est absent ou renvoie une erreur de connexion, démarrez `ydotoold` (ou vérifiez votre service `ydotool.service`) en ciblant `/run/user/1000/.ydotool_socket`.

2. **Lancer le script Python** :
   Exécutez le fichier `.py` (dans PyCharm ou en ligne de commande dans votre `.venv`) et repérez l'adresse affichée dans la console :
   ```text
   Interface iPod : http://<IP_LOCALE>:8085
   ```

3. **Ouvrir l'interface sur le mobile** :
   Connectez l'appareil (téléphone / iPod) au même réseau local et ouvrez `http://<IP_LOCALE>:8085` dans le navigateur.

4. **Tester le clavier et les caractères spéciaux** :
   Allez dans **Clavier (AZERTY)**, saisissez du texte (y compris des caractères spéciaux comme `?`, `!`, `:`, `/`) et appuyez sur **Envoyer**, ou testez **Espace**, **Retour** et **Entree**. Vérifiez dans les logs que `/type` et `/key` répondent en `200` (et non `500`).

5. **Consulter le monitoring** :
   Ouvrez **Monitoring** pour suivre CPU, RAM, disque (`/`), charge, uptime, batterie et températures (mise à jour toutes les 3 secondes ou via **Rafraichir**).