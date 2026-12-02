# Inspiration visuelle (lue par l'usine)

Les images de CE dossier (png, jpg, jpeg, webp, gif) sont envoyées au
designer UX en base64, dans le même message que ce texte. mistral-large-4
est vision : il les VOIT.

Ce fichier = le « brief qui va avec ». Dis ce qu'il faut prendre dans les
images (couleurs, densité, esprit, une icône précise...) et ce qu'il faut
ignorer. Sans ce fichier, le designer n'a que les images.

Conseils :
- 3 à 6 images max : chaque image consomme des tokens.
- Des noms de fichiers évocateurs (moodboard-forest.png, palette-bureau.jpg)
  deviennent la légende de l'image pour le modèle.
- Ce sont des MOODBOARDS, pas des livrables : le designer s'en inspire,
  il ne recopie pas.

# L'autre dossier : assets-input/

Les fichiers déposés dans assets-input/ sont copiés TELS QUELS dans
app/assets/ par l'orchestrateur avant le développement (zéro token,
aucun agent ne les touche : le canal de livraison de l'usine est du
texte, une image binaire ne le survit pas). Le code de l'app les
référence par chemin (ex. assets/logo.png) sans les régénérer.
