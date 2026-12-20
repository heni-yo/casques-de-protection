import { IonButton, IonButtons, IonHeader, IonTitle, IonToolbar } from '@ionic/react';

import { appeler, fermerSession, session } from '../api';

const Entete = ({ titre }) => {
  const deconnecter = async () => {
    // On ferme aussi la session locale si le serveur ne répond pas.
    await appeler('/deconnexion', { method: 'POST' }).catch(() => {});
    fermerSession();
    window.location.reload();
  };

  return (
    <IonHeader>
      <IonToolbar>
        <IonTitle>{titre}</IonTitle>
        <IonButtons slot="end">
          <span className="utilisateur">{session.utilisateur?.nom}</span>
          <IonButton onClick={deconnecter}>Déconnexion</IonButton>
        </IonButtons>
      </IonToolbar>
    </IonHeader>
  );
};

export default Entete;
