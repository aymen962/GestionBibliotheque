CREATE DATABASE IF NOT EXISTS gestion_bibliotheque
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE gestion_bibliotheque;


CREATE TABLE IF NOT EXISTS Auteurs (
    id_auteur       INT AUTO_INCREMENT PRIMARY KEY,
    nom             VARCHAR(100) NOT NULL,
    prenom          VARCHAR(100) NOT NULL,
    nationalite     VARCHAR(80),
    date_naissance  DATE,
    UNIQUE KEY uq_auteur_nom_prenom (nom, prenom)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE IF NOT EXISTS Livres (
    id_livre                INT AUTO_INCREMENT PRIMARY KEY,
    titre                   VARCHAR(255) NOT NULL,
    isbn                    VARCHAR(20)  NOT NULL,
    annee_publication       YEAR,
    genre                   VARCHAR(80),
    id_auteur               INT,
    exemplaires_total       INT NOT NULL DEFAULT 1,
    exemplaires_disponibles INT NOT NULL DEFAULT 1,
    UNIQUE KEY uq_isbn (isbn),
    CONSTRAINT chk_exemplaires CHECK (exemplaires_disponibles >= 0
                                  AND exemplaires_disponibles <= exemplaires_total),
    CONSTRAINT fk_livre_auteur
        FOREIGN KEY (id_auteur) REFERENCES Auteurs(id_auteur)
        ON DELETE SET NULL
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE IF NOT EXISTS Membres (
    id_membre        INT AUTO_INCREMENT PRIMARY KEY,
    nom              VARCHAR(100) NOT NULL,
    prenom           VARCHAR(100) NOT NULL,
    email            VARCHAR(150) NOT NULL,
    telephone        VARCHAR(20),
    date_inscription DATE        NOT NULL,
    actif            TINYINT(1)  NOT NULL DEFAULT 1,
    UNIQUE KEY uq_membre_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE IF NOT EXISTS Emprunts (
    id_emprunt              INT AUTO_INCREMENT PRIMARY KEY,
    id_membre               INT NOT NULL,
    id_livre                INT NOT NULL,
    date_emprunt            DATE NOT NULL,
    date_retour_prevue      DATE NOT NULL,
    date_retour_effective   DATE,
    statut                  ENUM('En cours','Retourné','En retard') NOT NULL DEFAULT 'En cours',
    CONSTRAINT fk_emprunt_membre
        FOREIGN KEY (id_membre) REFERENCES Membres(id_membre)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_emprunt_livre
        FOREIGN KEY (id_livre)  REFERENCES Livres(id_livre)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


INSERT INTO Auteurs (nom, prenom, nationalite, date_naissance) VALUES
('Hugo',         'Victor',      'Française',    '1802-02-26'),
('Camus',        'Albert',      'Française',    '1913-11-07'),
('Orwell',       'George',      'Britannique',  '1903-06-25'),
('Rowling',      'J. K.',       'Britannique',  '1965-07-31'),
('García Márquez','Gabriel',    'Colombienne',  '1927-03-06'),
('de Beauvoir',  'Simone',      'Française',    '1908-01-09'),
('Tolkien',      'J.R.R.',      'Britannique',  '1892-01-03'),
('Dostoïevski',  'Fiodor',      'Russe',        '1821-11-11'),
('Eco',          'Umberto',     'Italienne',    '1932-01-05'),
('Dumas',        'Alexandre',   'Française',    '1802-07-24');


INSERT INTO Livres (titre, isbn, annee_publication, genre, id_auteur, exemplaires_total, exemplaires_disponibles) VALUES
('Les Misérables',              '978-2-07-040850-4', 1862, 'Roman historique',  1, 3, 3),
('Notre-Dame de Paris',         '978-2-07-036024-5', 1831, 'Roman gothique',    1, 2, 2),
('L''Étranger',                 '978-2-07-036024-6', 1942, 'Roman',             2, 4, 4),
('La Peste',                    '978-2-07-036827-2', 1947, 'Roman',             2, 3, 2),
('1984',                        '978-0-45-228423-4', 1949, 'Dystopie',          3, 5, 5),
('La Ferme des animaux',        '978-2-07-036103-7', 1945, 'Allégorie',         3, 2, 2),
('Harry Potter à l''école…',    '978-2-07-054090-4', 1997, 'Fantasy',           4, 6, 5),
('Cent ans de solitude',        '978-2-07-036710-7', 1967, 'Réalisme magique',  5, 3, 3),
('Le Deuxième Sexe',            '978-2-07-036677-3', 1949, 'Essai',             6, 2, 2),
('Le Seigneur des anneaux',     '978-2-07-054342-4', 1954, 'Fantasy',           7, 4, 4),
('Crime et Châtiment',          '978-2-07-036978-1', 1866, 'Roman psychologique',8,3, 3),
('Le Nom de la rose',           '978-2-07-036121-1', 1980, 'Roman historique',  9, 2, 2),
('Les Trois Mousquetaires',     '978-2-07-036106-8', 1844, 'Roman d''aventure',10, 3, 3);


INSERT INTO Membres (nom, prenom, email, telephone, date_inscription, actif) VALUES
('Dupont',   'Marie',    'marie.dupont@email.com',   '0612345678', '2023-09-01', 1),
('Martin',   'Lucas',    'lucas.martin@email.com',   '0623456789', '2023-09-05', 1),
('Bernard',  'Sophie',   'sophie.bernard@email.com', '0634567890', '2023-10-12', 1),
('Thomas',   'Paul',     'paul.thomas@email.com',    '0645678901', '2024-01-15', 1),
('Robert',   'Emma',     'emma.robert@email.com',    '0656789012', '2024-02-20', 1),
('Petit',    'Julien',   'julien.petit@email.com',   '0667890123', '2024-03-01', 1),
('Durand',   'Clara',    'clara.durand@email.com',   '0678901234', '2024-04-10', 0),
('Leroy',    'Antoine',  'antoine.leroy@email.com',  '0689012345', '2024-05-18', 1),
('Moreau',   'Camille',  'camille.moreau@email.com', '0690123456', '2024-06-22', 1),
('Simon',    'Léa',      'lea.simon@email.com',       NULL,         '2024-07-30', 1);


INSERT INTO Emprunts (id_membre, id_livre, date_emprunt, date_retour_prevue, date_retour_effective, statut) VALUES
(1,  1,  '2025-01-10', '2025-01-24', '2025-01-22', 'Retourné'),
(2,  5,  '2025-01-15', '2025-01-29', '2025-01-28', 'Retourné'),
(3,  7,  '2025-02-01', '2025-02-15', NULL,          'En cours'),
(4,  4,  '2025-02-10', '2025-02-24', NULL,          'En retard'),
(5,  3,  '2025-02-20', '2025-03-06', '2025-03-04',  'Retourné'),
(6,  10, '2025-03-01', '2025-03-15', NULL,           'En cours'),
(8,  8,  '2025-03-05', '2025-03-19', NULL,           'En cours'),
(9,  12, '2025-03-10', '2025-03-24', NULL,           'En cours'),
(10, 2,  '2025-03-12', '2025-03-26', NULL,           'En cours'),
(1,  11, '2025-03-15', '2025-03-29', NULL,           'En cours');


UPDATE Livres SET exemplaires_disponibles = 3 WHERE id_livre = 7;   -- 1 emprunté
UPDATE Livres SET exemplaires_disponibles = 2 WHERE id_livre = 4;   -- 1 emprunté (en retard)
UPDATE Livres SET exemplaires_disponibles = 3 WHERE id_livre = 10;  -- 1 emprunté
UPDATE Livres SET exemplaires_disponibles = 2 WHERE id_livre = 8;   -- 1 emprunté
UPDATE Livres SET exemplaires_disponibles = 1 WHERE id_livre = 12;  -- 1 emprunté
UPDATE Livres SET exemplaires_disponibles = 1 WHERE id_livre = 2;   -- 1 emprunté
UPDATE Livres SET exemplaires_disponibles = 2 WHERE id_livre = 11;  -- 1 emprunté


CREATE TABLE IF NOT EXISTS Utilisateurs (
    id_user       INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(64)  NOT NULL,          
    role          ENUM('admin','user') NOT NULL DEFAULT 'user',
    nom_affiche   VARCHAR(100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


INSERT IGNORE INTO Utilisateurs (username, password_hash, role, nom_affiche) VALUES
('admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'admin', 'Administrateur'),
('user',  '12dea96fec20593566ab75692c9949596833adc9cb60f0bdea37d435b7d85cfd', 'user',  'Utilisateur');


SELECT 'Base de données gestion_bibliotheque créée avec succès !' AS message;
