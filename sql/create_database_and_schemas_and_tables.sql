-- Initialisation de BI_AGRI_DW dans SQL Server.
-- Les colonnes CSV restent en texte jusqu'au traitement SSIS.
USE [master];
GO

IF DB_ID(N'BI_AGRI_DW') IS NULL
    CREATE DATABASE [BI_AGRI_DW];
GO

USE [BI_AGRI_DW];
GO

IF SCHEMA_ID(N'stg') IS NULL
    EXEC(N'CREATE SCHEMA [stg] AUTHORIZATION [dbo]');
IF SCHEMA_ID(N'dw') IS NULL
    EXEC(N'CREATE SCHEMA [dw] AUTHORIZATION [dbo]');
GO

-- CSV 02_Cultural_practices _and_economic_costs.csv
IF OBJECT_ID(N'stg.PratiquesBrutes', N'U') IS NULL
BEGIN
    CREATE TABLE [stg].[PratiquesBrutes]
    (
        [id_ligne_brute] bigint IDENTITY(1, 1) NOT NULL,
        [id_lot] nvarchar(38) NOT NULL,
        [charge_utc] datetime2(3) NOT NULL DEFAULT (SYSUTCDATETIME()),
        [DATE] nvarchar(128) NULL,
        [YEAR] nvarchar(128) NULL,
        [WEEK] nvarchar(128) NULL,
        [DAP] nvarchar(128) NULL,
        [BLOCK] nvarchar(128) NULL,
        [TREATMENT] nvarchar(128) NULL,
        [CONTROL] nvarchar(128) NULL,
        [BASIL] nvarchar(128) NULL,
        [PARSLEY] nvarchar(128) NULL,
        [LETTUCE] nvarchar(128) NULL,
        [ONION] nvarchar(128) NULL,
        [FRENCH_BEAN] nvarchar(128) NULL,
        [CROP] nvarchar(128) NULL,
        [INTERVENTION] nvarchar(128) NULL,
        [INPUT] nvarchar(128) NULL,
        [AMOUNT] nvarchar(128) NULL,
        [AMOUNT_UNIT] nvarchar(128) NULL,
        [INPUT_UNIT_PRICE] nvarchar(128) NULL,
        [PRICE_UNIT] nvarchar(128) NULL,
        [INPUT_COST] nvarchar(128) NULL,
        [PEST_TARGETED] nvarchar(128) NULL,
        [WORKING_TIME] nvarchar(128) NULL,
        [HOURLY_LABOR_COST] nvarchar(128) NULL,
        [LABOR_COST] nvarchar(128) NULL,
        [DETAILS] nvarchar(128) NULL,
        CONSTRAINT [PK_PratiquesBrutes] PRIMARY KEY CLUSTERED ([id_lot], [id_ligne_brute])
    );
END;
GO

-- CSV 04_Irrigation_soil_water_tension_and_climatic_condition.csv
IF OBJECT_ID(N'stg.IrrigationMeteoBrute', N'U') IS NULL
BEGIN
    CREATE TABLE [stg].[IrrigationMeteoBrute]
    (
        [id_ligne_brute] bigint IDENTITY(1, 1) NOT NULL,
        [id_lot] nvarchar(38) NOT NULL,
        [charge_utc] datetime2(3) NOT NULL DEFAULT (SYSUTCDATETIME()),
        [JOUR] nvarchar(128) NULL,
        [YEAR] nvarchar(128) NULL,
        [WEEK] nvarchar(128) NULL,
        [DAP] nvarchar(128) NULL,
        [SIA_I] nvarchar(128) NULL,
        [TIA_I] nvarchar(128) NULL,
        [SIA_II] nvarchar(128) NULL,
        [TIA_II] nvarchar(128) NULL,
        [SIA_III] nvarchar(128) NULL,
        [TIA_III] nvarchar(128) NULL,
        [PET] nvarchar(128) NULL,
        [SWT_ONION_I_1] nvarchar(128) NULL,
        [SWT_ONION_I_2] nvarchar(128) NULL,
        [SWT_BASIL_I_1] nvarchar(128) NULL,
        [SWT_BASIL_I_2] nvarchar(128) NULL,
        [SWT_BASIL_I_3] nvarchar(128) NULL,
        [SWT_PARSLEY_I_1] nvarchar(128) NULL,
        [SWT_PARSLEY_I_2] nvarchar(128) NULL,
        [SWT_FRENCH_BEAN_I_1] nvarchar(128) NULL,
        [SWT_FRENCH_BEAN_I_2] nvarchar(128) NULL,
        [SWT_CONTROL_I_1] nvarchar(128) NULL,
        [SWT_CONTROL_I_2] nvarchar(128) NULL,
        [SWT_LETTUCE_I_1] nvarchar(128) NULL,
        [SWT_LETTUCE_I_2] nvarchar(128) NULL,
        [SWT_LETTUCE_I_3] nvarchar(128) NULL,
        [SWT_ONION_II_1] nvarchar(128) NULL,
        [SWT_ONION_II_2] nvarchar(128) NULL,
        [SWT_ONION_II_3] nvarchar(128) NULL,
        [SWT_BASIL_II_1] nvarchar(128) NULL,
        [SWT_BASIL_II_2] nvarchar(128) NULL,
        [SWT_PARSLEY_II_1] nvarchar(128) NULL,
        [SWT_PARSLEY_II_2] nvarchar(128) NULL,
        [SWT_PARSLEY_II_3] nvarchar(128) NULL,
        [SWT_FRENCH_BEAN_II_1] nvarchar(128) NULL,
        [SWT_FRENCH_BEAN_II_2] nvarchar(128) NULL,
        [SWT_CONTROL_II_1] nvarchar(128) NULL,
        [SWT_CONTROL_II_2] nvarchar(128) NULL,
        [SWT_CONTROL_II_3] nvarchar(128) NULL,
        [SWT_LETTUCE_II_1] nvarchar(128) NULL,
        [SWT_LETTUCE_II_2] nvarchar(128) NULL,
        [SWT_LETTUCE_II_3] nvarchar(128) NULL,
        [SWT_ONION_III_1] nvarchar(128) NULL,
        [SWT_ONION_III_2] nvarchar(128) NULL,
        [SWT_ONION_III_3] nvarchar(128) NULL,
        [SWT_BASIL_III_1] nvarchar(128) NULL,
        [SWT_BASIL_III_2] nvarchar(128) NULL,
        [SWT_BASIL_III_3] nvarchar(128) NULL,
        [SWT_PARSLEY_III_1] nvarchar(128) NULL,
        [SWT_PARSLEY_III_2] nvarchar(128) NULL,
        [SWT_PARSLEY_III_3] nvarchar(128) NULL,
        [SWT_FRENCH_BEAN_III_1] nvarchar(128) NULL,
        [SWT_FRENCH_BEAN_III_2] nvarchar(128) NULL,
        [SWT_CONTROL_III_1] nvarchar(128) NULL,
        [SWT_CONTROL_III_2] nvarchar(128) NULL,
        [SWT_LETTUCE_III_1] nvarchar(128) NULL,
        [SWT_LETTUCE_III_2] nvarchar(128) NULL,
        [D_MIN_ST_I] nvarchar(128) NULL,
        [D_MIN_ST_II] nvarchar(128) NULL,
        [D_MIN_ST_III] nvarchar(128) NULL,
        [D_MAX_ST_I] nvarchar(128) NULL,
        [D_MAX_ST_II] nvarchar(128) NULL,
        [D_MAX_ST_III] nvarchar(128) NULL,
        [D_AV_ST_I] nvarchar(128) NULL,
        [D_AV_ST_II] nvarchar(128) NULL,
        [D_AV_ST_III] nvarchar(128) NULL,
        [N_MIN_ST_I] nvarchar(128) NULL,
        [N_MIN_ST_II] nvarchar(128) NULL,
        [N_MIN_ST_III] nvarchar(128) NULL,
        [N_MAX_ST_I] nvarchar(128) NULL,
        [N_MAX_ST_II] nvarchar(128) NULL,
        [N_MAX_ST_III] nvarchar(128) NULL,
        [N_AV_ST_I] nvarchar(128) NULL,
        [N_AV_ST_II] nvarchar(128) NULL,
        [N_AV_ST_III] nvarchar(128) NULL,
        [AV_ST_I] nvarchar(128) NULL,
        [AV_ST_II] nvarchar(128) NULL,
        [AV_ST_III] nvarchar(128) NULL,
        [D_MIN_AT_I] nvarchar(128) NULL,
        [D_MIN_AT_II] nvarchar(128) NULL,
        [D_MIN_AT_III] nvarchar(128) NULL,
        [D_MAX_AT_I] nvarchar(128) NULL,
        [D_MAX_AT_II] nvarchar(128) NULL,
        [D_MAX_AT_III] nvarchar(128) NULL,
        [D_AV_AT_I] nvarchar(128) NULL,
        [D_AV_AT_II] nvarchar(128) NULL,
        [D_AV_AT_III] nvarchar(128) NULL,
        [N_MIN_AT_I] nvarchar(128) NULL,
        [N_MIN_AT_II] nvarchar(128) NULL,
        [N_MIN_AT_III] nvarchar(128) NULL,
        [N_MAX_AT_I] nvarchar(128) NULL,
        [N_MAX_AT_II] nvarchar(128) NULL,
        [N_MAX_AT_III] nvarchar(128) NULL,
        [N_AV_AT_I] nvarchar(128) NULL,
        [N_AV_AT_II] nvarchar(128) NULL,
        [N_AV_AT_III] nvarchar(128) NULL,
        [AV_AT_I] nvarchar(128) NULL,
        [AV_AT_II] nvarchar(128) NULL,
        [AV_AT_III] nvarchar(128) NULL,
        [D_MIN_RH_I] nvarchar(128) NULL,
        [D_MIN_RH_II] nvarchar(128) NULL,
        [D_MIN_RH_III] nvarchar(128) NULL,
        [D_MAX_RH_I] nvarchar(128) NULL,
        [D_MAX_RH_II] nvarchar(128) NULL,
        [D_MAX_RH_III] nvarchar(128) NULL,
        [D_AV_RH_I] nvarchar(128) NULL,
        [D_AV_RH_II] nvarchar(128) NULL,
        [D_AV_RH_III] nvarchar(128) NULL,
        [N_MIN_RH_I] nvarchar(128) NULL,
        [N_MIN_RH_II] nvarchar(128) NULL,
        [N_MIN_RH_III] nvarchar(128) NULL,
        [N_MAX_RH_I] nvarchar(128) NULL,
        [N_MAX_RH_II] nvarchar(128) NULL,
        [N_MAX_RH_III] nvarchar(128) NULL,
        [N_AV_RH_I] nvarchar(128) NULL,
        [N_AV_RH_II] nvarchar(128) NULL,
        [N_AV_RH_III] nvarchar(128) NULL,
        [AV_RH_I] nvarchar(128) NULL,
        [AV_RH_II] nvarchar(128) NULL,
        [AV_RH_III] nvarchar(128) NULL,
        CONSTRAINT [PK_IrrigationMeteoBrute] PRIMARY KEY CLUSTERED ([id_lot], [id_ligne_brute])
    );
END;
GO

-- CSV 06_Dynamics_of_yield_economic_benefit_and_defect_incidence.csv
IF OBJECT_ID(N'stg.RecoltesBrutes', N'U') IS NULL
BEGIN
    CREATE TABLE [stg].[RecoltesBrutes]
    (
        [id_ligne_brute] bigint IDENTITY(1, 1) NOT NULL,
        [id_lot] nvarchar(38) NOT NULL,
        [charge_utc] datetime2(3) NOT NULL DEFAULT (SYSUTCDATETIME()),
        [DATE] nvarchar(128) NULL,
        [YEAR] nvarchar(128) NULL,
        [WEEK] nvarchar(128) NULL,
        [DAP] nvarchar(128) NULL,
        [BLOCK] nvarchar(128) NULL,
        [TREATMENT] nvarchar(128) NULL,
        [CROP] nvarchar(128) NULL,
        [MY] nvarchar(128) NULL,
        [UNIT_PRICE] nvarchar(128) NULL,
        [BENEFITS] nvarchar(128) NULL,
        [UY] nvarchar(128) NULL,
        [RY] nvarchar(128) NULL,
        [NMP] nvarchar(128) NULL,
        [NUP] nvarchar(128) NULL,
        [IMMATURE] nvarchar(128) NULL,
        [DEFORMED] nvarchar(128) NULL,
        [APHID] nvarchar(128) NULL,
        [BUG] nvarchar(128) NULL,
        [BOLTED] nvarchar(128) NULL,
        [WILTED] nvarchar(128) NULL,
        [THRIPS] nvarchar(128) NULL,
        [MOLLUSC] nvarchar(128) NULL,
        [BLOSSOM_AND_ROT] nvarchar(128) NULL,
        [SUNBURNED] nvarchar(128) NULL,
        [CLICK_BEETLE] nvarchar(128) NULL,
        [TIP_BURN] nvarchar(128) NULL,
        [VIRUS] nvarchar(128) NULL,
        [RODENT_BIRD] nvarchar(128) NULL,
        [LEAF_MINER] nvarchar(128) NULL,
        [CORKY_MARK] nvarchar(128) NULL,
        [ROTTEN] nvarchar(128) NULL,
        [CATERPILLAR] nvarchar(128) NULL,
        [DISCOLORED] nvarchar(128) NULL,
        [RHIZOCTONIA] nvarchar(128) NULL,
        [BOTRYTIS] nvarchar(128) NULL,
        [POWDERY_MILDEW] nvarchar(128) NULL,
        [NECROSED] nvarchar(128) NULL,
        [OVER_RIPPED] nvarchar(128) NULL,
        [BROKEN] nvarchar(128) NULL,
        [SCLEROTINIA] nvarchar(128) NULL,
        [CRACKED] nvarchar(128) NULL,
        [SPIDERMITE] nvarchar(128) NULL,
        [SOOTY_MOLD] nvarchar(128) NULL,
        [OTHER] nvarchar(128) NULL,
        [MILDEW] nvarchar(128) NULL,
        [OFF_TYPE] nvarchar(128) NULL,
        CONSTRAINT [PK_RecoltesBrutes] PRIMARY KEY CLUSTERED ([id_lot], [id_ligne_brute])
    );
END;
GO

-- CSV 08_Sweet_pepper_pests_and_beneficials.csv
IF OBJECT_ID(N'stg.ObservationsFeuillesBrutes', N'U') IS NULL
BEGIN
    CREATE TABLE [stg].[ObservationsFeuillesBrutes]
    (
        [id_ligne_brute] bigint IDENTITY(1, 1) NOT NULL,
        [id_lot] nvarchar(38) NOT NULL,
        [charge_utc] datetime2(3) NOT NULL DEFAULT (SYSUTCDATETIME()),
        [DATE] nvarchar(128) NULL,
        [YEAR] nvarchar(128) NULL,
        [WEEK] nvarchar(128) NULL,
        [DAP] nvarchar(128) NULL,
        [BLOCK] nvarchar(128) NULL,
        [TREATMENT] nvarchar(128) NULL,
        [ROW] nvarchar(128) NULL,
        [PLANT_ID] nvarchar(128) NULL,
        [LEAF_POSTION] nvarchar(128) NULL,
        [APHID] nvarchar(128) NULL,
        [APHID_PARASITISM_RATE] nvarchar(128) NULL,
        [APHIDOLETES] nvarchar(128) NULL,
        [LADYBIRD] nvarchar(128) NULL,
        [LACEWING] nvarchar(128) NULL,
        [HOVERFLY] nvarchar(128) NULL,
        [SPIDERMITE] nvarchar(128) NULL,
        [PHYTOSEIULUS] nvarchar(128) NULL,
        [O_PHYTOSEIIDAE] nvarchar(128) NULL,
        [FELTIELLA] nvarchar(128) NULL,
        [WHITEFLY_A] nvarchar(128) NULL,
        [WHITEFLY_L] nvarchar(128) NULL,
        [WHITEFLY_L_PARASITISM_RATE] nvarchar(128) NULL,
        [THRIPS] nvarchar(128) NULL,
        [LEAFMINER] nvarchar(128) NULL,
        [LEAFHOPPER] nvarchar(128) NULL,
        [POWDERY_MILDEW] nvarchar(128) NULL,
        CONSTRAINT [PK_ObservationsFeuillesBrutes] PRIMARY KEY CLUSTERED ([id_lot], [id_ligne_brute])
    );
END;
GO

-- CSV 09_Sweet_pepper_root_necrosis.csv
IF OBJECT_ID(N'stg.ObservationsRacinesBrutes', N'U') IS NULL
BEGIN
    CREATE TABLE [stg].[ObservationsRacinesBrutes]
    (
        [id_ligne_brute] bigint IDENTITY(1, 1) NOT NULL,
        [id_lot] nvarchar(38) NOT NULL,
        [charge_utc] datetime2(3) NOT NULL DEFAULT (SYSUTCDATETIME()),
        [DATE] nvarchar(128) NULL,
        [YEAR] nvarchar(128) NULL,
        [WEEK] nvarchar(128) NULL,
        [DAP] nvarchar(128) NULL,
        [BLOCK] nvarchar(128) NULL,
        [TREATMENT] nvarchar(128) NULL,
        [ROW] nvarchar(128) NULL,
        [PLANT_ID] nvarchar(128) NULL,
        [RNI] nvarchar(128) NULL,
        [P_LYCOPERSICI] nvarchar(128) NULL,
        [A_TUMEFACIENS] nvarchar(128) NULL,
        CONSTRAINT [PK_ObservationsRacinesBrutes] PRIMARY KEY CLUSTERED ([id_lot], [id_ligne_brute])
    );
END;
GO
