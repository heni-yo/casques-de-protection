import { IonButton, IonCard, IonCardContent, IonContent, IonPage, useIonViewWillEnter } from '@ionic/react';
import { useState } from 'react';

import { dateLocale, envoyerPhoto, lireJson, NOMS_ETATS } from '../api';
import Entete from '../composants/Entete';
import ImageProtegee from '../composants/ImageProtegee';

export default function Galerie({ utilisateur }) {
  const [resultat, setResultat] = useState({ images: [], page: 1, pages: 1, total: 0 });
  const [message, setMessage] = useState('');

  // Le serveur limite les résultats aux images que le compte peut consulter.
  async function charger(page) {
    try {
      setResultat(await lireJson('/images?page=' + page));
    } catch (erreur) {
      setMessage(erreur.message);
    }
  }

  useIonViewWillEnter(() => {
    charger(resultat.page);
  }, [resultat.page]);

  // L'import web permet d'annoter la photo avant de demander une analyse.
  async function importer(evenement) {
    const fichier = evenement.target.files[0];
    if (!fichier) return;
    evenement.target.value = '';
    try {
      const image = await envoyerPhoto(fichier, crypto.randomUUID());
      setMessage('Image ' + image.id + ' importée.');
      charger(1);
    } catch (erreur) {
      setMessage(erreur.message);
    }
  }

  return (
    <IonPage>
      <Entete titre="Images" />
      <IonContent className="ion-padding">
        {utilisateur.role !== 'administrateur' && (
          <label>
            Importer une image
            <input type="file" accept="image/jpeg,image/png" onChange={importer} />
          </label>
        )}
        <p role="status">{message}</p>
        <p>{resultat.total} image(s)</p>
        <div className="galerie">
          {resultat.images.map((image) => (
            <IonCard key={image.id} routerLink={'/images/' + image.id}>
              <ImageProtegee chemin={'/images/' + image.id + '/miniature'} alt={'Image ' + image.id} />
              <IonCardContent>
                <strong>
                  Image {image.id} · {image.auteur}
                </strong>
                <p>{dateLocale(image.date_reception)}</p>
                {NOMS_ETATS[image.etat || 'sans_analyse']}
              </IonCardContent>
            </IonCard>
          ))}
        </div>
        {resultat.pages > 1 && (
          <nav>
            <IonButton disabled={resultat.page === 1} onClick={() => charger(resultat.page - 1)}>
              Précédente
            </IonButton>
            {resultat.page} / {resultat.pages}
            <IonButton disabled={resultat.page === resultat.pages} onClick={() => charger(resultat.page + 1)}>
              Suivante
            </IonButton>
          </nav>
        )}
      </IonContent>
    </IonPage>
  );
}
