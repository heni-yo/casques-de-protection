import { IonButton, IonContent, IonHeader, IonPage, IonTitle, IonToolbar } from '@ionic/react';
import { useRef, useState } from 'react';

const SERVEUR = 'http://localhost:8000';

const Home = () => {
  const [photo, setPhoto] = useState('');
  const [message, setMessage] = useState('');
  const [detections, setDetections] = useState([]);
  const [taille, setTaille] = useState({ largeur: 0, hauteur: 0 });
  const champ = useRef(null);

  const afficherPhoto = (evenement) => {
    const fichier = evenement.target.files?.[0];
    if (fichier) {
      setPhoto(URL.createObjectURL(fichier));
      setMessage('');
      setDetections([]);
    }
  };

  const analyserPhoto = async () => {
    try {
      setMessage('Analyse en cours…');
      const image = await fetch(photo).then((reponse) => reponse.blob());
      const formulaire = new FormData();
      formulaire.append('fichier', image, 'photo.jpg');
      const reponse = await fetch(`${SERVEUR}/detecter`, { method: 'POST', body: formulaire });
      if (!reponse.ok) {
        setMessage("Le serveur n'a pas pu analyser la photo.");
        return;
      }
      const resultat = await reponse.json();
      setDetections(resultat);
      setMessage(`${resultat.length} tête(s) détectée(s). Résultat automatique, non validé par un humain.`);
    } catch {
      setMessage('Serveur injoignable.');
    }
  };

  const trait = taille.largeur / 200;

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonTitle>Casques de protection</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <input ref={champ} type="file" accept="image/*" capture="environment" hidden onChange={afficherPhoto} />
        <IonButton onClick={() => champ.current?.click()}>Prendre une photo</IonButton>
        <IonButton onClick={analyserPhoto} disabled={!photo}>
          Analyser
        </IonButton>
        <p>{message}</p>
        <ul>
          {detections.map((detection, numero) => (
            <li key={numero}>
              {detection.classe === 'sans_casque' ? 'Tête sans casque (rouge)' : 'Tête avec casque (vert)'} : score{' '}
              {detection.score.toFixed(2)}
            </li>
          ))}
        </ul>
        {photo && (
          <div style={{ position: 'relative', display: 'inline-block', maxWidth: '100%' }}>
            <img
              src={photo}
              alt="Photo prise"
              style={{ display: 'block', maxWidth: '100%' }}
              onLoad={(e) =>
                setTaille({ largeur: e.currentTarget.naturalWidth, hauteur: e.currentTarget.naturalHeight })
              }
            />
            <svg
              viewBox={`0 0 ${taille.largeur} ${taille.hauteur}`}
              style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%' }}
            >
              {detections.map((detection, numero) => {
                const [gauche, haut, droite, bas] = detection.boite;
                const couleur = detection.classe === 'sans_casque' ? 'red' : 'lime';
                return (
                  <g key={numero}>
                    <rect
                      x={gauche}
                      y={haut}
                      width={droite - gauche}
                      height={bas - haut}
                      fill="none"
                      stroke={couleur}
                      strokeWidth={trait}
                      strokeDasharray={trait * 3}
                    />
                    <text x={gauche} y={haut - trait * 2} fill={couleur} fontSize={trait * 6}>
                      {detection.score.toFixed(2)}
                    </text>
                  </g>
                );
              })}
            </svg>
          </div>
        )}
      </IonContent>
    </IonPage>
  );
};

export default Home;
