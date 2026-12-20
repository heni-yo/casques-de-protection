# Casques de protection

On peut prendre une photo sur Android ou l’importer sur le web. YOLO encadre en vert les têtes avec casque et en rouge les têtes sans casque. Un responsable peut ensuite corriger et valider le résultat.

## Première installation

J’ai utilisé Windows avec Git, Python 3.14 et Node.js 24. Dans PowerShell, lancer ces commandes une seule fois.

```powershell
git clone https://github.com/heni-yo/casques-de-protection.git
Set-Location casques-de-protection
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd --prefix app ci
.\.venv\Scripts\python.exe -m serveur.creer_admin
```

La dernière commande crée la base SQLite et demande un nom et un mot de passe pour l’administrateur. Utiliser un mot de passe fictif, car il est enregistré en clair dans cette version de démonstration.

Le modèle entraîné se trouve dans `runs/detect/entrainement/weights/best.pt`. On peut donc analyser une photo sans refaire l’entraînement.

## Lancer l’application web

Ouvrir deux terminaux dans le dossier `casques-de-protection`, là où se trouve ce fichier.

**Terminal 1 — serveur FastAPI**

```powershell
.\.venv\Scripts\python.exe -m uvicorn serveur.main:app
```

**Terminal 2 — application Ionic**

```powershell
npm.cmd --prefix app run dev -- --open
```

Le navigateur s’ouvre sur [localhost:5173](http://localhost:5173). L’adresse du serveur dans la page de connexion est `http://localhost:8000`.

## Essayer avec une photo

1. Se connecter comme administrateur. Dans **Comptes**, créer un opérateur et un responsable, puis se déconnecter.
2. Avec le compte opérateur, aller dans **Images**, importer une photo JPG ou PNG, l’ouvrir et cliquer sur **Analyser**.
3. Se déconnecter et passer au compte responsable. Ouvrir la même photo et cliquer sur **Modifier les boîtes**. Pour ajouter une boîte, choisir la classe et cliquer sur deux coins opposés autour de la tête.
4. Cliquer sur **Enregistrer la correction**, puis sur **Valider**. Le bouton **Voir le modèle** permet de comparer avec la détection initiale.

## Lancer sur un émulateur Android

Garder FastAPI ouvert. Il faut le SDK Android 37, Java 25 et un appareil virtuel déjà créé. Avec les chemins par défaut de Windows, ouvrir un autre terminal à la racine du projet.

```powershell
$env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk"
$env:JAVA_HOME = "$env:ProgramFiles\Android\Android Studio\jbr"
Set-Location app
npm.cmd run build
npx.cmd cap run android
```

Choisir l’émulateur si Capacitor propose plusieurs appareils. Garder l’adresse `http://10.0.2.2:8000` et se connecter comme opérateur. Dans **Capture**, prendre une photo et confirmer l’envoi.

La photo apparaît aussi dans **Images** sur le web. Les deux applications utilisent la même base SQLite sur le PC qui lance FastAPI. Chaque nouvelle installation démarre avec une base vide.
