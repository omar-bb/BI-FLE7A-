USE [BI_AGRI_DW];
GO

IF OBJECT_ID(N'dw.REF_FICHE_EPHY', N'U') IS NULL
BEGIN
    CREATE TABLE [dw].[REF_FICHE_EPHY]
    (
        [id_pesticide] int NOT NULL,
        [fiche_ephy] nvarchar(2048) NOT NULL,
        CONSTRAINT [PK_REF_FICHE_EPHY] PRIMARY KEY ([id_pesticide]),
        CONSTRAINT [FK_REF_FICHE_EPHY_Pesticide] FOREIGN KEY ([id_pesticide])
            REFERENCES [dw].[DIM_PESTICIDE] ([id_pesticide]),
        CONSTRAINT [CK_REF_FICHE_EPHY_URL]
            CHECK ([fiche_ephy] LIKE N'https://ephy.anses.fr/ppp/_%')
    );
END;
GO

-- Relancer ce controle apres le chargement SSIS.
SELECT p.[id_pesticide], p.[code_produit], f.[fiche_ephy]
FROM [dw].[DIM_PESTICIDE] AS p
LEFT JOIN [dw].[REF_FICHE_EPHY] AS f ON f.[id_pesticide] = p.[id_pesticide]
ORDER BY p.[code_produit];
