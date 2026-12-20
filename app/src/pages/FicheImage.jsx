import { IonButton, IonContent, IonPage, useIonViewWillEnter } from '@ionic/react';
import { useState } from 'react';
import { useParams } from 'react-router-dom';

import { analyserPhoto, dateLocale, envoyerJson, lireJson, NOMS_CLASSES, NOMS_ETATS } from '../api';
import Editeur from '../composants/Editeur';
import Entete from '../composants/Entete';
import PhotoBoites from '../composants/PhotoBoites';

export default function FicheImage({ utilisateur }) {
  const { numero } = useParams();
  const chemin = '/images/' + numero;
  const responsable = utilisateur.role === 'responsable';

  const [image, setImage] = useState(null);
  const [analyse, setAnalyse] = useState(null);
  const [correction, setCorrection] = useState(null);
  const [voirModele, setVoirModele] = useState(false);
  const [edition, setEdition] = useState(false);
  const [occupe, setOccupe] = useState(false);
  const [message, setMessage] = useState('');

  async function charger() {
    setMessage('');
    try {
      const fiche = await lireJson(chemin);
      // Le serveur renvoie les versions de la plus récente à la plus ancienne.
      const analyses = await lireJson(chemin + '/analyses');
      const corrections = await lireJson(chemin + '/annotations');
      setImage(fiche);
      setAnalyse(analyses[0]);
      setCorrection(corrections[0]);
    } catch (erreur) {
      setMessage(erreur.message);
    }
  }

  useIonViewWillEnter(() => {
    setEdition(false);
    setVoirModele(false);
    charger();
  }, [numero]);

  // La photo peut déjà être en cours d'analyse sur un autre appareil.
  const enCours = analyse?.etat === 'en_attente' || analyse?.etat === 'en_cours';

  async function analyser() {
    setOccupe(true);
    setMessage('Analyse en cours…');
    try {
      const resultat = await analyserPhoto(numero);
      setAnalyse(resultat);
      setVoirModele(true);
      setMessage('');
    } catch (erreur) {
      setMessage(erreur.message);
    } finally {
      setOccupe(false);
    }
  }

  async function enregistrer(boites) {
    setOccupe(true);
    try {
      const version = await envoyerJson(chemin + '/annotations', { boites });
      setCorrection(version);
      setVoirModele(false);
      setEdition(false);
      setMessage('Correction enregistrée.');
    } catch (erreur) {
      setMessage(erreur.message);
    } finally {
      setOccupe(false);
    }
  }

  async function valider() {
    try {
      setCorrection(await envoyerJson('/annotations/' + correction.id + '/valider', {}));
      setMessage('Correction validée.');
    } catch (erreur) {
      setMessage(erreur.message);
    }
  }

  async function signaler() {
    const texte = window.prompt('Quelle détection faut-il corriger ?');
    if (!texte?.trim()) return;
    try {
      await envoyerJson(chemin + '/signalements', { message: texte });
      setMessage('Signalement ajouté au journal.');
    } catch (erreur) {
      setMessage(erreur.message);
    }
  }

  // Par défaut, on montre la correction humaine dès qu'elle existe.
  const humain = correction && !voirModele;
  const boites = humain ? correction.boites : analyse?.detections || [];

  return (
    <IonPage>
      <Entete titre={'Image ' + numero} />
      <IonContent className="ion-padding">
        <IonButton fill="clear" routerLink="/images" routerDirection="back">
          ← Images
        </IonButton>
        <p role="status">{message}</p>
        {(enCours || (!image && message)) && <IonButton onClick={charger}>Actualiser</IonButton>}
        {image && (
          <p>
            {image.nom_original} · Reçue le {dateLocale(image.date_reception)}
          </p>
        )}

        {image && edition && (
          <Editeur
            image={image}
            boitesDepart={boites}
            onEnregistrer={enregistrer}
            onAnnuler={() => setEdition(false)}
            occupe={occupe}
          />
        )}
        {image && !edition && (
          <>
            {correction && analyse && (
              <IonButton fill="outline" onClick={() => setVoirModele(!voirModele)}>
                {humain ? 'Voir le modèle' : 'Voir la correction'}
              </IonButton>
            )}
            {humain && (
              <p>
                Correction {correction.numero} ·{' '}
                {correction.date_validation ? 'Validée par ' + correction.validateur : 'À valider'}
              </p>
            )}
            {!humain && analyse && (
              <p>
                Analyse automatique · {NOMS_ETATS[analyse.etat]} · Seuil {analyse.seuil} {analyse.message_erreur}
              </p>
            )}
            {!humain && !analyse && <p>Photo originale, sans analyse.</p>}
            <PhotoBoites image={image} boites={boites} />
            {(humain || analyse?.etat === 'termine') && boites.length === 0 && (
              <p>{humain ? 'Aucune tête annotée.' : 'Aucune tête détectée.'}</p>
            )}
            <ol>
              {boites.map((b, index) => (
                <li key={index}>
                  {NOMS_CLASSES[b.classe]} {b.score !== undefined && ' · Score ' + b.score.toFixed(2)}
                </li>
              ))}
            </ol>
            {utilisateur.role !== 'administrateur' && (
              <IonButton disabled={enCours || occupe} onClick={analyser}>
                Analyser
              </IonButton>
            )}
            {utilisateur.role === 'operateur' && (
              <IonButton fill="outline" onClick={signaler}>
                Signaler une erreur
              </IonButton>
            )}
            {responsable && image.largeur && (
              <IonButton disabled={enCours || occupe} onClick={() => setEdition(true)}>
                Modifier les boîtes
              </IonButton>
            )}
            {responsable && humain && !correction.date_validation && (
              <IonButton color="success" disabled={occupe} onClick={valider}>
                Valider
              </IonButton>
            )}
          </>
        )}
      </IonContent>
    </IonPage>
  );
}
