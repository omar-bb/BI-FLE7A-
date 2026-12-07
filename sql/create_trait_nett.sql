USE [BI_AGRI_DW];
GO

IF OBJECT_ID(N'stg.TraitementsNettoyes', N'U') IS NULL
BEGIN
    CREATE TABLE [stg].[TraitementsNettoyes]
    (
        [id_lot] nvarchar(38) NOT NULL,
        [id_ligne_brute] bigint NOT NULL,
        [date_application] date NOT NULL,
        [bloc] nvarchar(128) NOT NULL,
        [culture] nvarchar(128) NOT NULL,
        [produit] nvarchar(128) NOT NULL,
        [cible] nvarchar(128) NULL,
        [quantite_source] decimal(18, 9) NOT NULL,
        [unite_source] nvarchar(128) NOT NULL,
        [dose_kg_ha] decimal(18, 9) NULL,
        [cout_intrant_eur_m2] decimal(18, 9) NULL,
        [cout_main_oeuvre_eur_m2] decimal(18, 9) NULL,
        CONSTRAINT [PK_TraitementsNettoyes]
            PRIMARY KEY ([id_lot], [id_ligne_brute]),
        CONSTRAINT [FK_TraitementsNettoyes_PratiquesBrutes]
            FOREIGN KEY ([id_lot], [id_ligne_brute])
            REFERENCES [stg].[PratiquesBrutes] ([id_lot], [id_ligne_brute])
    );
END;
GO

-- Relancer cette requete apres le package pour controler le lot choisi.
SELECT
    [id_lot],
    COUNT(*) AS [lignes_nettoyees],
    COUNT(DISTINCT [produit]) AS [produits],
    COUNT([dose_kg_ha]) AS [doses_massiques_converties],
    SUM(CASE WHEN [unite_source] = N'linear_meter/m²' AND [dose_kg_ha] IS NULL
             THEN 1 ELSE 0 END) AS [doses_en_longueur_preservees]
FROM [stg].[TraitementsNettoyes]
GROUP BY [id_lot];
