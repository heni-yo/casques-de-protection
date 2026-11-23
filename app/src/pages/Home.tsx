import { IonButton, IonContent, IonHeader, IonPage, IonTitle, IonToolbar } from '@ionic/react';
import { Camera } from '@capacitor/camera';
import { useState } from 'react';

const Home: React.FC = () => {
  const [photo, setPhoto] = useState('');

  const choisirPhoto = async () => {
    const choix = await Camera.chooseFromGallery({ webUseInput: true });
    setPhoto(choix.results[0].webPath ?? '');
  };

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonTitle>Casques de protection</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="ion-padding">
        <IonButton onClick={choisirPhoto}>Choisir une photo</IonButton>
        {photo && <img src={photo} alt="Photo choisie" />}
      </IonContent>
    </IonPage>
  );
};

export default Home;
