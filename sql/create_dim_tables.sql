USE [BI_AGRI_DW];
GO

IF OBJECT_ID(N'dw.DIM_MODALITE', N'U') IS NULL
BEGIN
    CREATE TABLE [dw].[DIM_MODALITE]
    (
        [id_modalite] int IDENTITY(1, 1) NOT NULL PRIMARY KEY,
        [code_modalite] nvarchar(128) NOT NULL UNIQUE
    );
END;

IF OBJECT_ID(N'dw.DIM_ENGRAIS', N'U') IS NULL
BEGIN
    CREATE TABLE [dw].[DIM_ENGRAIS]
    (
        [id_engrais] int IDENTITY(1, 1) NOT NULL PRIMARY KEY,
        [code_engrais] nvarchar(128) NOT NULL UNIQUE
    );
END;

IF OBJECT_ID(N'dw.DIM_MALADIE', N'U') IS NULL
BEGIN
    CREATE TABLE [dw].[DIM_MALADIE]
    (
        [id_maladie] int IDENTITY(1, 1) NOT NULL PRIMARY KEY,
        [code_indicateur] nvarchar(128) NOT NULL UNIQUE,
        [libelle_indicateur] nvarchar(160) NOT NULL,
        [organe] nvarchar(10) NOT NULL,
        [type_mesure] nvarchar(10) NOT NULL,
        CONSTRAINT [CK_DIM_MALADIE_Organe] CHECK ([organe] IN (N'FEUILLE', N'RACINE')),
        CONSTRAINT [CK_DIM_MALADIE_Type] CHECK ([type_mesure] IN (N'PRESENCE', N'INDICE'))
    );
END;
GO

-- Verifier les listes chargees depuis SSIS.
SELECT [id_modalite], [code_modalite] FROM [dw].[DIM_MODALITE] ORDER BY [code_modalite];
SELECT [id_engrais], [code_engrais] FROM [dw].[DIM_ENGRAIS] ORDER BY [code_engrais];
SELECT [code_indicateur], [libelle_indicateur], [organe], [type_mesure]
FROM [dw].[DIM_MALADIE]
ORDER BY [code_indicateur];
