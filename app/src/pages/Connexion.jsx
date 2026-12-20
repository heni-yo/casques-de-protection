import { IonButton, IonContent, IonHeader, IonInput, IonPage, IonTitle, IonToolbar } from '@ionic/react';
import { useState } from 'react';

import { envoyerJson, ouvrirSession, session } from '../api';

const Connexion = ({ onConnexion }) => {
  const [message, setMessage] = useState('');
  const [occupe, setOccupe] = useState(false);

  const seConnecter = async (evenement) => {
    evenement.preventDefault();
    const champs = new FormData(evenement.currentTarget);
    setOccupe(true);
    try {
      session.serveur = champs.get('serveur').trim().replace(/\/$/, '');
      const reponse = await envoyerJson('/connexion', {
        nom: champs.get('nom'),
        mot_de_passe: champs.get('mot_de_passe'),
      });
      // Pour la suite, Ionic conserve le jeton et les informations du compte.
      ouvrirSession(session.serveur, reponse.jeton, reponse.utilisateur);
      onConnexion(reponse.utilisateur);
    } catch (erreur) {
      setMessage(erreur.message);
    } finally {
      setOccupe(false);
    }
  };

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonTitle>Casques de protection</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <form onSubmit={seConnecter} className="compte">
          <IonInput
            name="serveur"
            label="Adresse du serveur"
            labelPlacement="stacked"
            value={session.serveur}
            required
          />
          <IonInput name="nom" label="Nom d'utilisateur" labelPlacement="stacked" required />
          <IonInput name="mot_de_passe" label="Mot de passe" labelPlacement="stacked" type="password" required />
          <p role="status">{message}</p>
          <IonButton type="submit" disabled={occupe} expand="block">
            Se connecter
          </IonButton>
        </form>
      </IonContent>
    </IonPage>
  );
};

export default Connexion;
