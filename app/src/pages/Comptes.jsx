import { IonButton, IonContent, IonInput, IonPage, useIonViewWillEnter } from '@ionic/react';
import { useState } from 'react';

import { envoyerJson, lireJson } from '../api';
import Entete from '../composants/Entete';

export default function Comptes() {
  const [comptes, setComptes] = useState([]);
  const [message, setMessage] = useState('');

  async function charger() {
    try {
      setComptes(await lireJson('/utilisateurs'));
    } catch (erreur) {
      setMessage(erreur.message);
    }
  }

  useIonViewWillEnter(() => {
    charger();
  });

  // Le serveur vérifie le rôle de l'administrateur avant de créer le compte.
  async function creer(evenement) {
    evenement.preventDefault();
    const formulaire = evenement.currentTarget;
    const champs = new FormData(formulaire);
    try {
      await envoyerJson('/utilisateurs', {
        nom: champs.get('nom'),
        mot_de_passe: champs.get('mot_de_passe'),
        role: champs.get('role'),
      });
      formulaire.reset();
      setMessage('Compte créé.');
      charger();
    } catch (erreur) {
      setMessage(erreur.message);
    }
  }

  return (
    <IonPage>
      <Entete titre="Comptes" />
      <IonContent className="ion-padding">
        <form onSubmit={creer} className="compte">
          <IonInput name="nom" label="Nom" required />
          <IonInput name="mot_de_passe" label="Mot de passe" type="password" autocomplete="new-password" required />
          <p>Démo locale. Choisis un mot de passe fictif, car il sera lisible dans la base.</p>
          <label>
            Rôle
            <select name="role">
              <option value="operateur">Opérateur</option>
              <option value="responsable">Responsable</option>
              <option value="administrateur">Administrateur</option>
            </select>
          </label>
          <IonButton type="submit">Créer le compte</IonButton>
        </form>
        <p role="status">{message}</p>
        <h2>Comptes existants</h2>
        {comptes.map((compte) => (
          <article key={compte.id}>
            {compte.nom} · {compte.role}
          </article>
        ))}
      </IonContent>
    </IonPage>
  );
}
