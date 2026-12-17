CREATE TABLE image (
    id INTEGER PRIMARY KEY,
    fichier TEXT NOT NULL,
    nom_original TEXT NOT NULL,
    taille INTEGER NOT NULL,
    date_capture TEXT,
    provenance_date_capture TEXT NOT NULL,
    date_reception TEXT NOT NULL
);
