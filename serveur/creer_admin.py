import getpass
import sqlite3
from serveur.base import connecter, maintenant, migrer
from serveur.comptes import hacher_mot_de_passe

migrer()
nom = input("Nom de l'administrateur : ").strip()
mot_de_passe = getpass.getpass("Mot de passe (8 caractères minimum, il ne s'affiche pas) : ")

if not nom or len(mot_de_passe) < 8:
    print("Nom vide ou mot de passe trop court : rien n'a été créé.")
else:
    connexion = connecter()
    try:
        connexion.execute(
            "INSERT INTO utilisateur (nom, mot_de_passe, role, date_creation) VALUES (?, ?, 'administrateur', ?)",
            (nom, hacher_mot_de_passe(mot_de_passe), maintenant()),
        )
        connexion.commit()
        print("Administrateur créé :", nom)
    except sqlite3.IntegrityError:
        print("Ce nom existe déjà : rien n'a été créé.")
    connexion.close()
