# 📚 Gestion de Bibliothèque
**Projet Python – 1ère Année Ingénieur Informatique**  
*Technologies : Python 3.10+ · CustomTkinter · MySQL 8.x · mysql-connector-python*

---

## Structure du projet

```
GestionBibliotheque/
├── main.py                  # Point d'entrée
├── config.py                # Paramètres de connexion BDD & thème
├── bibliotheque.sql         # Script SQL (CREATE TABLE + données de test)
├── database/
│   ├── auteurs.py           # Requêtes CRUD Auteurs
│   ├── livres.py            # Requêtes CRUD Livres
│   ├── membres.py           # Requêtes CRUD Membres
│   └── emprunts.py          # Requêtes CRUD Emprunts
├── ui/
│   ├── base_tab.py          # Classe de base des onglets (Treeview, recherche, export)
│   ├── tab_auteurs.py       # Onglet Auteurs
│   ├── tab_livres.py        # Onglet Livres
│   ├── tab_membres.py       # Onglet Membres
│   └── tab_emprunts.py      # Onglet Emprunts
└── utils/
    ├── db.py                # Connexion MySQL (requêtes paramétrées)
    ├── validators.py        # Validation des saisies
    └── export.py            # Export CSV
```

---

## Prérequis

| Outil | Version |
|---|---|
| Python | 3.10 ou supérieur |
| MySQL Server | 8.x (WAMP / XAMPP / MySQL Server natif) |
| pip | Dernière version recommandée |

---

## Installation

### 1. Cloner / extraire le projet
```bash
unzip Nom_Prenom_GestionBibliotheque.zip
cd GestionBibliotheque
```

### 2. Installer les dépendances Python
```bash
pip install mysql-connector-python
pip install customtkinter
```

### 3. Créer la base de données MySQL

Démarrez votre serveur MySQL (WAMP, XAMPP ou MySQL Server), puis exécutez le script SQL :

**Option A – via la ligne de commande :**
```bash
mysql -u root -p < bibliotheque.sql
```

**Option B – via phpMyAdmin ou MySQL Workbench :**
1. Ouvrez l'outil
2. Importez le fichier `bibliotheque.sql`
3. Exécutez-le

### 4. Configurer la connexion

Ouvrez `config.py` et ajustez les paramètres si nécessaire :

```python
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",       # Votre utilisateur MySQL
    "password": "",       # Votre mot de passe MySQL
    "database": "gestion_bibliotheque",
}
```

### 5. Lancer l'application

```bash
python main.py
```

---

## Fonctionnalités

### CRUD complet sur les 4 entités
| Entité | Ajouter | Modifier | Supprimer | Afficher |
|---|---|---|---|---|
| Auteurs | ✅ | ✅ | ✅ | ✅ |
| Livres | ✅ | ✅ | ✅ | ✅ |
| Membres | ✅ | ✅ | ✅ | ✅ |
| Emprunts | ✅ | ✅ | ✅ | ✅ |

### Fonctionnalités avancées
- 🔍 **Recherche dynamique** : filtre en temps réel sur tous les champs texte
- 🔃 **Tri des colonnes** : clic sur l'en-tête pour trier (ascendant / descendant)
- 📊 **Statistiques** : compteurs affichés en bas de chaque onglet
- 📤 **Export CSV** : exporte les données affichées (filtrées) en CSV UTF-8

### Spécificités Emprunts
- ↩️ Bouton **"Retour livre"** pour enregistrer le retour d'un exemplaire
- Mise à jour automatique du stock disponible lors d'un emprunt / retour

---

## Sécurité & bonnes pratiques

- ✅ Requêtes paramétrées (`%s`) — aucune concaténation SQL directe
- ✅ Connexions fermées après chaque opération (`cursor.close()` + `conn.close()`)
- ✅ Gestion des exceptions avec `try/except` et messages d'erreur clairs
- ✅ Paramètres de connexion externalisés dans `config.py`
- ✅ Validation des saisies côté interface (champs obligatoires, format dates, email…)
- ✅ Confirmations avant suppression (`messagebox.askyesno`)

---

## Données de test incluses

Le script SQL insère automatiquement :
- **10 auteurs** (Hugo, Camus, Orwell, Rowling, García Márquez…)
- **13 livres** (Les Misérables, 1984, Harry Potter, Le Seigneur des Anneaux…)
- **10 membres** (dont 1 inactif pour tester le filtre)
- **10 emprunts** (mix de statuts : En cours, Retourné, En retard)

---

## Sources utilisées

- Documentation officielle Tkinter : https://docs.python.org/3/library/tkinter.html
- Documentation CustomTkinter : https://customtkinter.tomschimansky.com/documentation/
- mysql-connector-python : https://dev.mysql.com/doc/connector-python/en/
- MySQL 8.0 Reference : https://dev.mysql.com/doc/refman/8.0/en/
"# GestionBibliotheque" 
