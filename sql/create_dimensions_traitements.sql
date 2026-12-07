USE [BI_AGRI_DW];
GO

IF OBJECT_ID(N'dw.DIM_TEMPS', N'U') IS NULL
BEGIN
    CREATE TABLE [dw].[DIM_TEMPS]
    (
        [id_temps] int NOT NULL PRIMARY KEY,
        [date_complete] date NOT NULL UNIQUE,
        [jour] tinyint NOT NULL,
        [mois] tinyint NOT NULL,
        [trimestre] tinyint NOT NULL,
        [annee] smallint NOT NULL
    );
END;

IF OBJECT_ID(N'dw.DIM_UNITE_SUIVI', N'U') IS NULL
BEGIN
    CREATE TABLE [dw].[DIM_UNITE_SUIVI]
    (
        [id_unite_suivi] int IDENTITY(1, 1) NOT NULL PRIMARY KEY,
        [code_station] nvarchar(32) NOT NULL,
        [code_bloc] nvarchar(128) NOT NULL,
        CONSTRAINT [UQ_DIM_UNITE_SUIVI_Station_Bloc] UNIQUE ([code_station], [code_bloc])
    );
END;

IF OBJECT_ID(N'dw.DIM_CULTURE', N'U') IS NULL
BEGIN
    CREATE TABLE [dw].[DIM_CULTURE]
    (
        [id_culture] int IDENTITY(1, 1) NOT NULL PRIMARY KEY,
        [code_culture] nvarchar(128) NOT NULL UNIQUE
    );
END;

IF OBJECT_ID(N'dw.DIM_PESTICIDE', N'U') IS NULL
BEGIN
    CREATE TABLE [dw].[DIM_PESTICIDE]
    (
        [id_pesticide] int IDENTITY(1, 1) NOT NULL PRIMARY KEY,
        [code_produit] nvarchar(128) NOT NULL UNIQUE
    );
END;
GO

-- Relancer ce controle apres execution du package SSIS.
SELECT N'DIM_TEMPS' AS [dimension], COUNT(*) AS [lignes] FROM [dw].[DIM_TEMPS]
UNION ALL
SELECT N'DIM_UNITE_SUIVI', COUNT(*) FROM [dw].[DIM_UNITE_SUIVI]
UNION ALL
SELECT N'DIM_CULTURE', COUNT(*) FROM [dw].[DIM_CULTURE]
UNION ALL
SELECT N'DIM_PESTICIDE', COUNT(*) FROM [dw].[DIM_PESTICIDE];
