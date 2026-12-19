# GLD PAY — dispositif transitoire Airtel Money RDC

Date : 19 décembre 2026  
Branche de travail : `gld-interim-airtel-rdc-contribution`  
Périmètre : préparation d'une première destination provisoire, avant l'ouverture de comptes propres à GLD.  
Statut : décision de conception ; aucune collecte réelle autorisée ou activée par ce document.

## 1. Décision opérationnelle communiquée par le responsable

Le responsable souhaite commencer avec son portefeuille Airtel Money en RDC (+243), enregistré à son identité et dont les plafonds ont été augmentés. Il prévoit ensuite d'ouvrir des comptes bancaires et des comptes de paiement au nom de GLD, puis de remplacer la destination provisoire.

Cette intention est enregistrée comme préférence de conception. Elle ne transforme pas le portefeuille personnel en compte marchand, ne prouve pas qu'Airtel ou un prestataire autorise l'encaissement de dons au nom d'une organisation, et ne permet pas à GLD de contourner les conditions contractuelles ou réglementaires.

## 2. Modèle transitoire à préparer

Préparer GLD PAY pour pouvoir gérer une destination provisoire avec les propriétés suivantes :

- pays de réception : République démocratique du Congo ;
- opérateur souhaité : Airtel Money ;
- titulaire : personne physique, nom légal communiqué uniquement dans le canal sécurisé du prestataire ;
- nature du compte : portefeuille personnel vérifié, plafonds augmentés, statut marchand non confirmé ;
- statut technique : `pending_provider_and_compliance_verification` ;
- paiements réels : désactivés par défaut ;
- numéro complet du portefeuille : jamais stocké dans Git, le code source, les journaux ou les pages publiques ;
- remplacement ultérieur : destination officielle bancaire/marchande de GLD, sans réécrire le parcours contributeur.

Le modèle de données doit séparer le titulaire de la destination, le bénéficiaire organisationnel, le prestataire, le compte de règlement et la destination comptable. Une destination personnelle ne doit jamais être étiquetée « compte bancaire GLD » ou « compte marchand GLD ».

## 3. Condition préalable non négociable

Avant de recevoir une contribution GLD sur ce portefeuille, obtenir une confirmation écrite d'Airtel Money et/ou du prestataire agréé qui traitera le paiement, indiquant explicitement :

1. que le portefeuille personnel identifié peut recevoir les fonds issus de la collecte décrite ;
2. que le titulaire peut recevoir ces fonds pour le compte ou au bénéfice de GLD, compte tenu du statut juridique actuel de GLD ;
3. que les paiements internationaux et les moyens de financement envisagés sont autorisés pour cette destination ;
4. les pays d'origine, devises, limites, frais, délais, remboursements et procédures de litige ;
5. les obligations d'identification, de déclaration, de tenue de registres et de séparation des fonds ;
6. les conditions de conversion ultérieure vers un compte bancaire ou marchand au nom de GLD.

Une possibilité de recevoir un transfert personnel international vers Airtel Money n'est pas une preuve que le même portefeuille peut recevoir des dons marchands ou des contributions institutionnelles.

Si le fournisseur n'autorise que les transferts personnels entre particuliers, GLD PAY ne doit pas présenter cette route comme une collecte officielle GLD. Elle peut rester documentée comme transfert personnel distinct, sans reçu officiel GLD et sans confusion avec le grand livre de l'organisation.

## 4. Parcours utilisateur à construire maintenant (sans encaissement)

- Le visiteur ouvre « Contribuer à GLD ».
- Il choisit un fonds, une mission, un projet ou une campagne autorisés.
- Il saisit un montant et choisit son pays d'envoi.
- GLD PAY affiche uniquement les méthodes dont l'encaissement et le règlement sont approuvés pour la destination sélectionnée.
- Tant que le portefeuille provisoire n'a pas été accepté pour cette utilisation, l'interface indique clairement : « Paiements en préparation — aucun paiement à envoyer pour le moment ».
- Aucun numéro de téléphone, PIN, OTP, code USSD, mot de passe ou donnée bancaire sensible n'est demandé dans GLD.
- Aucune capture d'écran fournie par un contributeur ne peut marquer une contribution comme reçue.
- Aucun reçu officiel n'est émis avant confirmation authentifiée et rapprochement.

L'interface doit rester compatible avec la future migration vers les comptes propres à GLD. Le changement de destination se fait par configuration contrôlée et journalisée, pas par une modification du parcours public.

## 5. Séparation et traçabilité pendant la période provisoire

Si une autorisation écrite est obtenue, établir avant le pilote :

- une référence unique pour chaque contribution ;
- une procédure de rapprochement avec les confirmations du prestataire et les mouvements Airtel ;
- un registre distinct des fonds personnels et des fonds de GLD ;
- une validation à deux personnes pour les corrections et rapprochements sensibles, lorsque les rôles disponibles le permettent ;
- un relevé périodique des montants reçus, frais, remboursements, écarts et transferts ultérieurs ;
- une information claire au contributeur sur le titulaire légal qui reçoit les fonds et sur le statut provisoire de la destination ;
- une procédure de suspension immédiate en cas de contestation, blocage, fraude ou changement des conditions Airtel.

Ne jamais enregistrer dans le grand livre GLD une somme qui n'a pas été confirmée comme reçue et rapprochée selon la procédure approuvée.

## 6. Migration vers les comptes propres à GLD

Lorsque GLD aura son entité juridique et ses propres comptes bancaires/marchands :

1. vérifier le titulaire légal exact et les documents d'enregistrement ;
2. ouvrir le compte au nom exact de l'entité ;
3. faire approuver le compte par le prestataire de paiement ;
4. configurer les méthodes et pays autorisés ;
5. exécuter des tests sandbox et un pilote limité ;
6. basculer la destination après double validation ;
7. conserver l'historique et l'audit de la période provisoire ;
8. désactiver l'ancienne destination personnelle pour toute nouvelle contribution GLD.

La migration ne doit ni supprimer l'historique, ni modifier rétroactivement le titulaire des anciennes transactions.

## 7. Garde-fous techniques

- Réutiliser le checkout, le registre de prestataires et le grand livre GLD existants.
- Ne pas créer de wallet GLD, de solde utilisateur, de séquestre ou de mécanisme P2P.
- Aucun prestataire n'est considéré partenaire avant vérification et contrat.
- Aucun secret ou numéro de portefeuille complet dans GitHub ou Railway source.
- Aucun paiement réel, webhook de production, migration de base de données ou changement de variable Railway dans cette phase.
- Ne pas modifier l'authentification, les permissions, les données PostgreSQL ou le ZIP original.
- Le déploiement reste séparé et ne doit pas être lancé avant revue du code et validation explicite des conditions d'encaissement.

## 8. Critères de passage à la phase suivante

La préparation technique peut avancer sans argent réel. Le pilote ne peut commencer que lorsque les six points de la section 3 sont confirmés par écrit, que la procédure de séparation et de rapprochement est approuvée et que le responsable a validé le lancement limité.


## 9. Vérification documentaire des canaux RDC

Consultation des pages officielles le 19 décembre 2026 :

- La FAQ Airtel Money RDC distingue l'« Abonné Grand Public » des partenaires de distribution et cite séparément les marchands, PME et communautés comme utilisateurs d'outils de paiement et de collecte de fonds. Elle précise que les demandes de partenariat de distribution (dealer/agent) nécessitent notamment des informations d'entreprise telles que RCCM et patente. Cette page ne confirme pas qu'un compte personnel à plafonds élevés peut encaisser des contributions institutionnelles : https://www.airtelmoney.cd/faq
- Les conditions générales Airtel Money RDC décrivent la réception et l'envoi de monnaie électronique entre utilisateurs, ainsi que les paiements auprès d'organisations caritatives et de commerçants participants. Elles ne suffisent pas à établir qu'un portefeuille personnel peut être utilisé comme compte de collecte GLD : https://cdn-webportal.airtelstream.net/website/airtel-money/drc/assets/pdf/AM_Customer_Subscriber_Conditions_Generales_utilisation_DRC_9_mai_2025.pdf
- La documentation API MaishaPay indique que l'API REST de collecte est destinée aux marchands corporates et requiert des clés API du compte marchand en mode Sandbox ou Live : https://www.maishapay.net/api_docs/ApiRest.html
- La documentation MaishaPay Checkout décrit une page de paiement hébergée pour les sites marchands : https://www.maishapay.net/api_docs/Checkout.html

**Conséquence technique :** le portefeuille personnel du responsable ne peut pas être directement branché à une API C2B MaishaPay en l'absence d'un compte marchand et des clés délivrées par le prestataire. Le fait que l'API prenne en charge Airtel Money en RDC ne signifie pas que le portefeuille du responsable est le compte de règlement autorisé.

Ces sources confirment l'existence de parcours grand public et marchands distincts. Elles ne constituent ni une autorisation individuelle Airtel, ni un avis juridique sur la collecte au bénéfice de GLD.

**Décision résumée :** préparer maintenant GLD PAY pour une destination Airtel Money RDC provisoire et remplaçable ; ne pas ouvrir la collecte sur le portefeuille personnel tant que son utilisation pour les contributions GLD n'est pas expressément autorisée.
