USE [BI_AGRI_DW];
GO

IF OBJECT_ID(N'dw.FACT_IRRIGATION', N'U') IS NULL
BEGIN
    CREATE TABLE [dw].[FACT_IRRIGATION]
    (
        [id_lot] nvarchar(38) NOT NULL,
        [id_ligne_brute] bigint NOT NULL,
        [id_temps] int NOT NULL,
        [id_unite_suivi] int NOT NULL,
        [aspersion_l_m2] decimal(18, 9) NULL,
        [goutte_a_goutte_l_m2] decimal(18, 9) NULL,
        CONSTRAINT [PK_FACT_IRRIGATION] PRIMARY KEY ([id_lot], [id_temps], [id_unite_suivi]),
        CONSTRAINT [FK_FACT_IRRIGATION_TEMPS] FOREIGN KEY ([id_temps]) REFERENCES [dw].[DIM_TEMPS] ([id_temps]),
        CONSTRAINT [FK_FACT_IRRIGATION_UNITE] FOREIGN KEY ([id_unite_suivi])
            REFERENCES [dw].[DIM_UNITE_SUIVI] ([id_unite_suivi])
    );
END;

IF OBJECT_ID(N'dw.FACT_METEO', N'U') IS NULL
BEGIN
    CREATE TABLE [dw].[FACT_METEO]
    (
        [id_lot] nvarchar(38) NOT NULL,
        [id_ligne_brute] bigint NOT NULL,
        [id_temps] int NOT NULL,
        [id_unite_suivi] int NOT NULL,
        [temperature_moyenne_c] decimal(18, 9) NULL,
        [humidite_relative_moyenne_pct] decimal(18, 9) NULL,
        CONSTRAINT [PK_FACT_METEO] PRIMARY KEY ([id_lot], [id_temps], [id_unite_suivi]),
        CONSTRAINT [FK_FACT_METEO_TEMPS] FOREIGN KEY ([id_temps]) REFERENCES [dw].[DIM_TEMPS] ([id_temps]),
        CONSTRAINT [FK_FACT_METEO_UNITE] FOREIGN KEY ([id_unite_suivi])
            REFERENCES [dw].[DIM_UNITE_SUIVI] ([id_unite_suivi])
    );
END;

IF OBJECT_ID(N'dw.FACT_RENDEMENT', N'U') IS NULL
BEGIN
    CREATE TABLE [dw].[FACT_RENDEMENT]
    (
        [id_lot] nvarchar(38) NOT NULL,
        [id_ligne_brute] bigint NOT NULL,
        [id_temps] int NOT NULL,
        [id_unite_suivi] int NOT NULL,
        [id_modalite] int NOT NULL,
        [id_culture] int NOT NULL,
        [rendement_commercialisable_kg_m2] decimal(18, 9) NULL,
        [rendement_non_commercialisable_kg_m2] decimal(18, 9) NULL,
        [residus_kg_m2] decimal(18, 9) NULL,
        [prix_vente_eur_kg] decimal(18, 9) NULL,
        [valorisation_eur_m2] decimal(18, 9) NULL,
        CONSTRAINT [PK_FACT_RENDEMENT] PRIMARY KEY
            ([id_lot], [id_temps], [id_unite_suivi], [id_modalite], [id_culture]),
        CONSTRAINT [FK_FACT_RENDEMENT_TEMPS] FOREIGN KEY ([id_temps]) REFERENCES [dw].[DIM_TEMPS] ([id_temps]),
        CONSTRAINT [FK_FACT_RENDEMENT_UNITE] FOREIGN KEY ([id_unite_suivi])
            REFERENCES [dw].[DIM_UNITE_SUIVI] ([id_unite_suivi]),
        CONSTRAINT [FK_FACT_RENDEMENT_MODALITE] FOREIGN KEY ([id_modalite])
            REFERENCES [dw].[DIM_MODALITE] ([id_modalite]),
        CONSTRAINT [FK_FACT_RENDEMENT_CULTURE] FOREIGN KEY ([id_culture])
            REFERENCES [dw].[DIM_CULTURE] ([id_culture])
    );
END;

IF OBJECT_ID(N'dw.FACT_FERTILISATION', N'U') IS NULL
BEGIN
    CREATE TABLE [dw].[FACT_FERTILISATION]
    (
        [id_lot] nvarchar(38) NOT NULL,
        [id_ligne_brute] bigint NOT NULL,
        [id_temps] int NOT NULL,
        [id_unite_suivi] int NOT NULL,
        [id_engrais] int NOT NULL,
        [quantite_g_m2] decimal(18, 9) NULL,
        [dose_kg_ha] decimal(18, 9) NULL,
        [prix_intrant_eur_g] decimal(18, 9) NULL,
        [cout_intrant_eur_m2] decimal(18, 9) NULL,
        [cout_main_oeuvre_eur_m2] decimal(18, 9) NULL,
        CONSTRAINT [PK_FACT_FERTILISATION] PRIMARY KEY ([id_lot], [id_ligne_brute]),
        CONSTRAINT [FK_FACT_FERTILISATION_TEMPS] FOREIGN KEY ([id_temps]) REFERENCES [dw].[DIM_TEMPS] ([id_temps]),
        CONSTRAINT [FK_FACT_FERTILISATION_UNITE] FOREIGN KEY ([id_unite_suivi])
            REFERENCES [dw].[DIM_UNITE_SUIVI] ([id_unite_suivi]),
        CONSTRAINT [FK_FACT_FERTILISATION_ENGRAIS] FOREIGN KEY ([id_engrais])
            REFERENCES [dw].[DIM_ENGRAIS] ([id_engrais])
    );
END;

IF OBJECT_ID(N'dw.FACT_OBSERVATION_MALADIE', N'U') IS NULL
BEGIN
    CREATE TABLE [dw].[FACT_OBSERVATION_MALADIE]
    (
        [id_lot] nvarchar(38) NOT NULL,
        [id_ligne_brute] bigint NOT NULL,
        [fichier_source] nvarchar(2) NOT NULL,
        [id_temps] int NOT NULL,
        [id_unite_suivi] int NOT NULL,
        [id_modalite] int NOT NULL,
        [id_culture] int NOT NULL,
        [id_maladie] int NOT NULL,
        [code_rang] nvarchar(128) NOT NULL,
        [code_plant] nvarchar(128) NOT NULL,
        [position_observation] nvarchar(128) NULL,
        [valeur] decimal(18, 9) NULL,
        CONSTRAINT [PK_FACT_OBSERVATION_MALADIE] PRIMARY KEY
            ([id_lot], [fichier_source], [id_ligne_brute], [id_maladie]),
        CONSTRAINT [FK_FACT_OBSERVATION_MALADIE_TEMPS] FOREIGN KEY ([id_temps])
            REFERENCES [dw].[DIM_TEMPS] ([id_temps]),
        CONSTRAINT [FK_FACT_OBSERVATION_MALADIE_UNITE] FOREIGN KEY ([id_unite_suivi])
            REFERENCES [dw].[DIM_UNITE_SUIVI] ([id_unite_suivi]),
        CONSTRAINT [FK_FACT_OBSERVATION_MALADIE_MODALITE] FOREIGN KEY ([id_modalite])
            REFERENCES [dw].[DIM_MODALITE] ([id_modalite]),
        CONSTRAINT [FK_FACT_OBSERVATION_MALADIE_CULTURE] FOREIGN KEY ([id_culture])
            REFERENCES [dw].[DIM_CULTURE] ([id_culture]),
        CONSTRAINT [FK_FACT_OBSERVATION_MALADIE_INDICATEUR] FOREIGN KEY ([id_maladie])
            REFERENCES [dw].[DIM_MALADIE] ([id_maladie]),
        CONSTRAINT [CK_FACT_OBSERVATION_MALADIE_FICHIER] CHECK ([fichier_source] IN (N'08', N'09'))
    );
END;
GO

-- Effectifs des chargements historiques.
SELECT N'FACT_IRRIGATION' AS [table_fait], [id_lot], COUNT(*) AS [lignes]
FROM [dw].[FACT_IRRIGATION] GROUP BY [id_lot]
UNION ALL
SELECT N'FACT_METEO', [id_lot], COUNT(*) FROM [dw].[FACT_METEO] GROUP BY [id_lot]
UNION ALL
SELECT N'FACT_RENDEMENT', [id_lot], COUNT(*) FROM [dw].[FACT_RENDEMENT] GROUP BY [id_lot]
UNION ALL
SELECT N'FACT_FERTILISATION', [id_lot], COUNT(*) FROM [dw].[FACT_FERTILISATION] GROUP BY [id_lot]
UNION ALL
SELECT N'FACT_OBSERVATION_MALADIE', [id_lot], COUNT(*)
FROM [dw].[FACT_OBSERVATION_MALADIE] GROUP BY [id_lot];

-- Les valeurs absentes restent visibles dans les controles.
SELECT [id_lot], COUNT(*) - COUNT([temperature_moyenne_c]) AS [temperatures_absentes],
       COUNT(*) - COUNT([humidite_relative_moyenne_pct]) AS [humidites_absentes]
FROM [dw].[FACT_METEO] GROUP BY [id_lot];

SELECT [id_lot], COUNT(*) - COUNT([residus_kg_m2]) AS [residus_absents]
FROM [dw].[FACT_RENDEMENT] GROUP BY [id_lot];

SELECT f.[id_lot], f.[fichier_source], d.[code_indicateur],
       COUNT(*) AS [lignes], COUNT(*) - COUNT(f.[valeur]) AS [valeurs_absentes],
       SUM(CASE WHEN d.[type_mesure] = N'PRESENCE' THEN CASE WHEN f.[valeur] = 1 THEN 1 ELSE 0 END END)
           AS [signaux_positifs]
FROM [dw].[FACT_OBSERVATION_MALADIE] AS f
JOIN [dw].[DIM_MALADIE] AS d ON d.[id_maladie] = f.[id_maladie]
GROUP BY f.[id_lot], f.[fichier_source], d.[code_indicateur];
