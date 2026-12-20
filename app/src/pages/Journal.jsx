import { IonButton, IonContent, IonPage, useIonViewWillEnter } from '@ionic/react';
import { useRef, useState } from 'react';

import { dateLocale, lireJson, NOMS_EVENEMENTS } from '../api';
import Entete from '../composants/Entete';

export default function Journal() {
  const formulaire = useRef(null);
  const [evenements, setEvenements] = useState([]);
  const [message, setMessage] = useState('');

  // Le formulaire devient une suite de paramètres après le ? de l'adresse.
  async function charger() {
    const filtres = new URLSearchParams(new FormData(formulaire.current));
    try {
      const resultat = await lireJson('/evenements?' + filtres);
      setEvenements(resultat.evenements);
      setMessage('');
    } catch (erreur) {
      setMessage(erreur.message);
    }
  }

  useIonViewWillEnter(() => {
    charger();
  });

  function filtrer(evenement) {
    evenement.preventDefault();
    charger();
  }

  return (
    <IonPage>
      <Entete titre="Journal" />
      <IonContent className="ion-padding">
        <form ref={formulaire} className="filtres" onSubmit={filtrer}>
          <label>
            Du <input type="date" name="debut" />
          </label>
          <label>
            Au <input type="date" name="fin" />
          </label>
          <IonButton type="submit">Filtrer</IonButton>
        </form>
        <p role="status">{message}</p>
        <p>Les 100 dernières activités au maximum, en heure de Montréal.</p>
        {evenements.length === 0 && <p>Aucune activité.</p>}
        {evenements.map((action) => (
          <article key={action.id}>
            <strong>{NOMS_EVENEMENTS[action.type] || action.type}</strong>
            {action.image_id && ' · Image ' + action.image_id}
            <p>
              {dateLocale(action.date)} · {action.utilisateur || 'Système'}
            </p>
            {action.details}
          </article>
        ))}
      </IonContent>
    </IonPage>
  );
}
