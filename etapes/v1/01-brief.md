Crée une petite application web qui affiche une vue annuelle d'activités personnelles.

Il y a 2 types d'activités :
- les événements ponctuels
- les périodes

Un événement est noté de * à ***. S'il n'y a pas de note, c'est **
Un événement est soit commun à un couple (par défaut) ou individuel (noté tl ou tc)

Une période est caractérisée par une date de début, de fin (toutes deux incluses dans la période) et un commentaire.

Les données brutes sont fournies ci-dessous. 
Elles sont à convertir préalablement en un simple fichier JSON qui sera fourni avec l'application : pas de base de données.

L'app doit être déployée gratuitement sur le web.
L'affichage sera fortement modifié par itérations successives portées par des retours clients.

Dans la 1ere itération, la vue est très simple et une idée de base serait l'image que tu peux trouver dans le fichier ex_map.png

-------------------------

Données brutes

2026 

jan
4, 8, 11, 13, 19, 22,25, 29tl,31
Fev
3, 6, 10tl, 11, 16, 19,22tl,24j, 26
Mars
5tl, 9, 12,15, 21qui, 26tl, 29tl
Avril
4tl,6,13tl,17tl,19, 24,28
May
1, 3tl, 5tl, 8,11,13***, 16***,17tl, 20tl,27tl,29**,31**
Juin
6tl, 7tl,10tl, 14, 16,20***, 23TL, 24tl,26tl,30tl
Juillet 
6tl, 7tl,11,13***,14,16***,18,19***,20***,24,25,31***
Aout
3,5,8,14***, 16,18,25,29tl,30
Septembre 
2,5tl,6***,8tl,9,13***, 15tl,18tl,21,28
Octobre
4,8nui***,15,15tl,17tl,20nui,23,27,27tl,30
Novembre
3,7,7tl,12,16,17,21, 23tl,26tl,29

periods:
28/2 --> 7/3: mauvaise période
28/3 --> 5/4: malade
19/4 --> 22/4: absent 
3/5 --> 7/5: absent
17/5 --> 28/5: absent
01/6 --> 13/6: absent
21/06 --> 08/07: absent
23/08 --> 03/09: kids
14/09 --> 20/09: absent
15/10 --> 20/10: absent
1/11 --> 3/11: absent
7/11 --> 11/11: absent
23/11 --> 27/11: absent



