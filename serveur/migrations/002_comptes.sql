CREATE TABLE utilisateur (
    id INTEGER PRIMARY KEY,
    nom TEXT NOT NULL UNIQUE,
    mot_de_passe TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('operateur', 'responsable', 'administrateur')),
    actif INTEGER NOT NULL DEFAULT 1,
    date_creation TEXT NOT NULL
);

CREATE TABLE jeton (
    valeur TEXT PRIMARY KEY,
    utilisateur_id INTEGER NOT NULL REFERENCES utilisateur (id),
    date_creation TEXT NOT NULL
);

ALTER TABLE image ADD COLUMN auteur_id INTEGER REFERENCES utilisateur (id);
