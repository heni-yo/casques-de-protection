from getpass import getpass
from fastapi import HTTPException
from serveur.base import connecter, initialiser_base
from serveur.comptes import ajouter_compte

initialiser_base()
nom = input("Nom de l'administrateur : ")
mot_de_passe = getpass("Mot de passe fictif (enregistré en clair dans la base) : ")

connexion = connecter()
try:
    admin = ajouter_compte(connexion, nom, mot_de_passe, "administrateur")
    connexion.commit()
    print("Administrateur créé :", admin["nom"])
except HTTPException as erreur:
    print(erreur.detail)
finally:
    connexion.close()
