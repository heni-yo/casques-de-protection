import { Camera } from '@capacitor/camera';
import { IonButton, IonContent, IonPage } from '@ionic/react';
import { useState } from 'react';

import { analyserPhoto, envoyerPhoto } from '../api';
import Entete from '../composants/Entete';

export default function Capture() {
  const [apercu, setApercu] = useState(null);
  const [message, setMessage] = useState('');
  const [occupe, setOccupe] = useState(false);
  const [imageId, setImageId] = useState(null);

  async function prendre(galerie) {
    try {
      const options = { quality: 85, webUseInput: true };
      let photo;
      if (galerie) {
        const choix = await Camera.chooseFromGallery(options);
        photo = choix.results[0];
      } else {
        photo = await Camera.takePhoto(options);
      }
      if (!photo) return;
      // On ignore la date de prise de vue des photos importées.
      setApercu({ adresse: photo.webPath, date: galerie ? null : new Date().toISOString(), id: crypto.randomUUID() });
      setMessage('');
      setImageId(null);
    } catch (erreur) {
      setMessage('Aucune photo. ' + erreur.message);
    }
  }

  async function confirmer() {
    setOccupe(true);
    setMessage('Envoi en cours…');
    let image;
    try {
      // La photo part directement vers le serveur après confirmation.
      const reponse = await fetch(apercu.adresse);
      if (!reponse.ok) throw new Error('Impossible de lire la photo.');
      const photo = await reponse.blob();
      image = await envoyerPhoto(photo, apercu.id, apercu.date);
      setImageId(image.id);
      setApercu(null);

      setMessage('Photo envoyée. Analyse en cours…');
      const analyse = await analyserPhoto(image.id, apercu.id);
      if (analyse.etat === 'echec') {
        setMessage('Échec de l’analyse. ' + analyse.message_erreur);
      } else if (analyse.etat === 'termine') {
        setMessage('Analyse terminée. Ouvre la photo pour voir le résultat.');
      }
    } catch (erreur) {
      if (image) {
        setMessage('Photo enregistrée. Ouvre sa fiche pour vérifier l’analyse.');
      } else {
        setMessage(erreur.message);
      }
    } finally {
      setOccupe(false);
    }
  }

  return (
    <IonPage>
      <Entete titre="Capture" />
      <IonContent className="ion-padding">
        {apercu ? (
          <>
            <img className="apercu" src={apercu.adresse} alt="Aperçu avant envoi" />
            <IonButton disabled={occupe} onClick={confirmer}>
              Confirmer l’envoi
            </IonButton>
            <IonButton disabled={occupe} fill="outline" onClick={() => setApercu(null)}>
              Annuler
            </IonButton>
          </>
        ) : (
          <>
            <IonButton disabled={occupe} onClick={() => prendre(false)}>
              Prendre une photo
            </IonButton>
            <IonButton disabled={occupe} fill="outline" onClick={() => prendre(true)}>
              Choisir une photo
            </IonButton>
          </>
        )}
        <p role="status">{message}</p>
        {imageId && !occupe && <IonButton routerLink={'/images/' + imageId}>Ouvrir la photo</IonButton>}
      </IonContent>
    </IonPage>
  );
}
