-- 1. Démo locale uniquement. Utiliser des mots de passe fictifs.
CREATE TABLE IF NOT EXISTS utilisateur (
    id INTEGER PRIMARY KEY,
    nom TEXT NOT NULL UNIQUE,
    mot_de_passe TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('operateur', 'responsable', 'administrateur')),
    actif INTEGER NOT NULL DEFAULT 1,
    date_creation TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS jeton (
    valeur TEXT PRIMARY KEY,
    utilisateur_id INTEGER NOT NULL REFERENCES utilisateur(id),
    date_creation TEXT NOT NULL
);

-- 2. La photo reste sur le disque. SQLite garde son nom et ses informations.
-- Le même id_client empêche de créer deux images lors d'un nouvel essai.
CREATE TABLE IF NOT EXISTS image (
    id INTEGER PRIMARY KEY,
    fichier TEXT NOT NULL,
    nom_original TEXT NOT NULL,
    taille INTEGER NOT NULL,
    date_capture TEXT,
    provenance_date_capture TEXT NOT NULL,
    date_reception TEXT NOT NULL,
    auteur_id INTEGER REFERENCES utilisateur(id),
    id_client TEXT,
    largeur INTEGER,
    hauteur INTEGER
);
CREATE UNIQUE INDEX IF NOT EXISTS image_unique_par_client ON image(auteur_id, id_client);

-- 3. Une image peut avoir plusieurs analyses. Chaque analyse garde ses détections.
CREATE TABLE IF NOT EXISTS version_modele (
    id INTEGER PRIMARY KEY,
    nom TEXT NOT NULL,
    fichier TEXT NOT NULL,
    empreinte TEXT NOT NULL UNIQUE,
    date_ajout TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS analyse (
    id INTEGER PRIMARY KEY,
    image_id INTEGER NOT NULL REFERENCES image(id),
    demandeur_id INTEGER NOT NULL REFERENCES utilisateur(id),
    id_client TEXT NOT NULL,
    seuil REAL NOT NULL,
    version_modele_id INTEGER REFERENCES version_modele(id),
    etat TEXT NOT NULL CHECK (etat IN ('en_attente', 'en_cours', 'termine', 'echec')),
    message_erreur TEXT,
    date_demande TEXT NOT NULL,
    date_debut TEXT,
    date_fin TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS analyse_unique_par_client ON analyse(demandeur_id, id_client);

CREATE TABLE IF NOT EXISTS detection (
    id INTEGER PRIMARY KEY,
    analyse_id INTEGER NOT NULL REFERENCES analyse(id),
    classe TEXT NOT NULL,
    score REAL NOT NULL,
    x1 REAL NOT NULL,
    y1 REAL NOT NULL,
    x2 REAL NOT NULL,
    y2 REAL NOT NULL
);

-- 4. Les corrections humaines sont séparées des résultats du modèle.
-- Une annotation sans boîte signifie que la photo ne contient aucune tête.
CREATE TABLE IF NOT EXISTS annotation (
    id INTEGER PRIMARY KEY,
    image_id INTEGER NOT NULL REFERENCES image(id),
    numero INTEGER NOT NULL,
    auteur_id INTEGER NOT NULL REFERENCES utilisateur(id),
    date_creation TEXT NOT NULL,
    validateur_id INTEGER REFERENCES utilisateur(id),
    date_validation TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS annotation_unique_numero ON annotation(image_id, numero);

CREATE TABLE IF NOT EXISTS annotation_boite (
    id INTEGER PRIMARY KEY,
    annotation_id INTEGER NOT NULL REFERENCES annotation(id),
    classe TEXT NOT NULL CHECK (classe IN ('avec_casque', 'sans_casque')),
    x1 REAL NOT NULL,
    y1 REAL NOT NULL,
    x2 REAL NOT NULL,
    y2 REAL NOT NULL
);

-- 5. Le journal indique qui a fait quoi et à quel moment.
CREATE TABLE IF NOT EXISTS evenement (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    type TEXT NOT NULL,
    utilisateur_id INTEGER REFERENCES utilisateur(id),
    image_id INTEGER REFERENCES image(id),
    details TEXT NOT NULL DEFAULT ''
);
